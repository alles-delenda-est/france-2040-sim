"""Accounts -> growth -> jobs and pay -> households -> taxes and benefits -> accounts.

What stays from the published accounts: the no-reform path, the first-year yield of each lever, the
size of each growth effect, the balance gained when growth is shared evenly, and the multiplier.
What households change, year by year (``macro/household_feedback.py``):

1. ``yield_ratio``: the yield of each lever as the population ages;
2. ``growth_receipts_md``: who gets the jobs and the pay, hence how much growth brings in; and taxes
   on the pay that a cut in employers' contributions or a later retirement creates.

Debt and interest follow. GDP does not react a second time: the approved growth effects already hold
the response of households, so one pass is enough."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np

from france_2040.config import END_YEAR, GDP_2025_MD, START_YEAR
from france_2040.macro.growth_effects import (
    CHANNELS,
    JOBS_CHANNEL,
    build_up_share,
    growth_effects_pct,
    jobs_effects_pct,
    legal_age_effect_per_year_pct,
)
from france_2040.macro.household_feedback import NO_FEEDBACK, HouseholdFeedback
from france_2040.macro.tax_financing import params_for
from france_2040.parameters import (
    BENEFIT_TAX_RETURN_SHARE,
    EMPLOYER_SSC_WAGE_PASS_THROUGH,
    EQUINOXE_SAVINGS_MD,
    SHARED_YIELD_TO_2026,
    YOUTH_JOB_OUTPUT,
)
from france_2040.shared_assumptions import shared_value
from france_2040.simulator import (
    SimulationRequest,
    SimulationResult,
    _estimate_lever_impacts_2026_md,
    reference_request_for,
    run_simulation,
)

from .effects import (
    WAGE_STEP,
    Effects,
    Package,
    compute_effects,
    household_vat_scale,
    tax_reform,
    vat_per_point,
)
from .home_prices import (
    LAND_IN_HOMES,
    TAX_IN_PRICES_FROM,
    building_change,
    land_tax_change,
    payment_factors,
)
from .law import Future, Outcome, Year
from .parameters import (
    CAPITAL_PER_GDP,
    CAPITAL_TAX_RATE,
    HELD_BACK_CASE,
    NEW_JOBS_FROM_UNEMPLOYMENT,
    OUTPUT_OF_NEW_JOBS,
    PASS_THROUGH_FIRST_YEARS,
    PASS_THROUGH_YEARS,
    PAY_AFTER_PRODUCTIVITY,
    PAY_OF_EMPLOYEES_MD,
    PROFIT_TAX_RATE,
)
from .rents import private_rent_change

YEARS = tuple(range(START_YEAR, END_YEAR + 1))
# Years for which the law is applied; the others are interpolated
EVAL_YEARS = (2026, 2030, 2035, 2040, 2045, 2050, 2056)

# How each lever's lasting effect on GDP reaches people. ``age_legal`` is computed person by person
# and ``immigration_selection`` goes to newcomers: neither raises the pay of those described here.
_HOURS = (
    *("cotis_patronales_delta", "smic_rgdu_slope"),
    *("tva_normal", "csg_activite_delta", "ir_bareme_delta"),
)
_PRODUCTIVITY = (
    *("logement_offre_plu", "is_impots_prod", "energie_deregulation"),
    "services_concurrence",
)
_JOBS = ("travail_assurance_chomage",)
# Levers policyengine-fr applies to these households, with the value that means "no change"
_LAW_LEVERS = {
    **dict.fromkeys(
        (
            *("af_deplafonnement", "af_premier_enfant_ou_taux", "ir_bareme_delta", "pfu_delta"),
            *("csg_activite_delta", "travail_assurance_chomage", "ir_abattement_pensions"),
        ),
        0.0,
    ),
    "ir_plafond_qf": 1.0,
}
_AT_ONCE = ("af_deplafonnement", "lvt_scenario")  # yes/no: in force from the first year


@dataclass(frozen=True)
class Growth:
    """Changes against no reform in one year: %, and millions of full-year jobs."""

    gdp: float
    pay: float  # pay of people already in work
    capital: float
    pay_behind: float  # productivity gains that pay has not caught up with yet
    jobs_unemployed: float  # to people on benefit or working part of the year
    jobs_inactive: float
    # Jobs from unemployment insurance reform, millions, included above: the accounts do not count
    # the benefits they save
    uncounted_jobs: float
    jobs_young: float = 0.0  # to people under 25, from the measures for them


@dataclass(frozen=True)
class Mixed:
    """Expected changes by household once growth and events are weighted by their chance."""

    d_pay: np.ndarray  # change of income from growth, by household
    d_jobs: np.ndarray
    d_capital: np.ndarray
    d_age: np.ndarray  # later retirement
    d_age_pensions: np.ndarray
    p_job: np.ndarray
    p_lose: np.ndarray
    p_young: np.ndarray  # one more job for someone under 25
    p_later: float  # share of later retirements kept, to hold the pensions saved in the accounts
    # What growth and the measures bring beyond the yields the accounts start from, by cause;
    # billions of the year's units
    receipts: dict[str, float]
    shared_evenly: float  # receipts from 1 % of GDP if all pay and capital income rose by 1 %
    growth_taxes: float  # taxes, employees' contributions and VAT paid by households on growth


@dataclass(frozen=True)
class LinkResult:
    request: SimulationRequest
    accounts: SimulationResult  # with households
    without_households: SimulationResult
    reference: SimulationResult
    growth: dict[int, Growth]
    mixed: dict[int, Mixed]
    effects: dict[int, Effects]
    scenario: Scenario
    already_counted: dict[int, float]  # tax on growth held by the accounts, bn at the GDP of 2025
    yield_ratios: dict[str, list[float]]
    receipts_md: dict[int, float]  # sent to the accounts, billions of current euros
    # Option: payments on loans by year of purchase if rates followed those of the State, without
    # and with the reform (``home_prices.payment_factors``)
    loan_rates: tuple[dict[int, float], dict[int, float]]


def interpolate(by_year: Mapping[int, float]) -> list[float]:
    known = sorted(by_year)
    return [float(np.interp(y, known, [by_year[k] for k in known])) for y in YEARS]


def pass_through(year: int) -> float:
    """Share of a cut in employers' contributions that has reached pay by ``year``."""
    first, last = PASS_THROUGH_YEARS
    done = float(np.clip((year - START_YEAR - first) / (last - first), 0.0, 1.0))
    return PASS_THROUGH_FIRST_YEARS + done * (
        EMPLOYER_SSC_WAGE_PASS_THROUGH - PASS_THROUGH_FIRST_YEARS
    )


def pay_after(gain_by_year: Sequence[float]) -> float:
    """Pay in the last year given, after productivity gains that came year by year (%)."""
    waits, shares = zip(*PAY_AFTER_PRODUCTIVITY, strict=True)
    steps = np.diff(np.concatenate([[0.0], np.asarray(gain_by_year, dtype=float)]))
    waited = np.arange(steps.size)[::-1]
    return float(np.sum(steps * np.interp(waited, waits, shares)))


def units(year: Year) -> float:
    """Units of ``Year`` for one 2026 euro of a sum that keeps its share of GDP."""
    return year.law.growth.wages / SHARED_YIELD_TO_2026


def current_euros(accounts: SimulationResult, year: int) -> float:
    """Current euros in ``year`` for one euro at the GDP of 2025."""
    return accounts.apu_rows[year - START_YEAR].yb_md / GDP_2025_MD


class Scenario:
    """A package in one band: what its accounts imply for households."""

    def __init__(self, request: SimulationRequest) -> None:
        self.request = request
        impacts = _estimate_lever_impacts_2026_md(
            request.levers,
            request.financement,
            request.band,
            sigma_zero_floor=request.sigma_zero_floor,
            cap_rate=request.lvt_capitalisation_rate,
            tier3_haircut=request.tier3_haircut,
            corporate_effect=request.corporate_effect,
        )
        self.static, self.services, self.financing = impacts[0], impacts[2], impacts[5]
        sizes = {
            "vat_financing_md": self.financing["tva"],
            "csg_financing_md": self.financing["csg"],
            "very_pessimistic": request.sigma_zero_floor,
        }
        channel = {lever: ch for ch, levers in CHANNELS.items() for lever in levers}
        lasting = growth_effects_pct(
            request.levers, request.band, corporate_effect=request.corporate_effect, **sizes
        )
        self.lasting = {
            k: np.array([v * build_up_share(channel[k], i) for i in range(len(YEARS))])
            for k, v in lasting.items()
        }
        self.jobs = {
            k: np.array([v * build_up_share(JOBS_CHANNEL, i) for i in range(len(YEARS))])
            for k, v in jobs_effects_pct(request.levers, request.band, **sizes).items()
        }
        for k in _JOBS:
            self.jobs[k] = self.lasting[k]
        self.lasting["age_legal"] = self.lasting["age_legal"] + legal_age_effect_per_year_pct(
            request.band, very_pessimistic=request.sigma_zero_floor
        ) * np.array([request.years_added_in(y) for y in YEARS])

    def growth(self, accounts: SimulationResult, year: int, workers: float) -> Growth:
        """``workers``: millions of people in work without reform."""
        i = year - START_YEAR
        rows = accounts.apu_rows
        gains = np.sum([self.lasting[k] for k in _PRODUCTIVITY], axis=0) + [
            r.ai_tfp_level_pct for r in rows
        ]
        hours = float(sum(self.lasting[k][i] for k in _HOURS))
        jobs = {k: float(v[i]) for k, v in self.jobs.items()}
        per_pct = workers / 100.0 / OUTPUT_OF_NEW_JOBS
        unemployed = sum(NEW_JOBS_FROM_UNEMPLOYMENT.get(k, 0.75) * v for k, v in jobs.items())
        # Passing demand: 0.35 point of unemployment per point of GDP (shared value); the rest
        # through hours and bonuses
        demand = rows[i].yd_pct
        through_jobs = shared_value("emploi.kappa") * demand
        caught_up = pay_after(gains[: i + 1])
        return Growth(
            gdp=rows[i].ys_pct + demand,
            pay=hours + caught_up + demand - through_jobs,
            pay_behind=float(gains[i]) - caught_up,
            capital=CAPITAL_PER_GDP
            * (
                hours
                + float(gains[i])
                + sum(jobs.values())
                + demand
                + float(self.lasting["age_legal"][i])
                + float(self.lasting["emploi_jeunes"][i])
            ),
            jobs_unemployed=per_pct * unemployed + through_jobs * workers / 100.0,
            jobs_inactive=per_pct * (sum(jobs.values()) - unemployed),
            uncounted_jobs=per_pct * sum(jobs[k] for k in _JOBS),
            jobs_young=workers / 100.0 * float(self.lasting["emploi_jeunes"][i]) / YOUTH_JOB_OUTPUT,
        )

    def package(self, year: Year, yearly_tax_per_euro: float = 0.0) -> Package:
        """``yearly_tax_per_euro``: see ``home_prices.land_tax_change``."""
        i = year.year - START_YEAR
        ramp, ramp_before = min(1.0, i / 4.0), min(1.0, max(i - 1, 0) / 4.0)
        levers = self.request.levers
        applied = {
            k: none + (levers[k] - none) * (1.0 if k in _AT_ONCE and i else ramp)
            for k, none in _LAW_LEVERS.items()
            if k in levers
        }
        if i and levers.get("lvt_scenario"):
            applied["lvt_scenario"] = levers["lvt_scenario"]
        applied["indexation_pensions"] = levers.get("indexation_pensions", 0.0) * ramp
        vat = levers.get("tva_normal", 0.0) + self.financing["tva"] / (
            params_for("tva").yield_md_per_pt_2025 * SHARED_YIELD_TO_2026
        )
        csg = self.financing["csg"] / (
            params_for("csg").yield_md_per_pt_2025 * SHARED_YIELD_TO_2026
        )
        homes = (
            levers.get("logement_offre_plu", 0.0),
            self.request.band,
            self.request.sigma_zero_floor,
        )
        land_tax = land_tax_change(yearly_tax_per_euro, self.financing["lvt_incremental"])
        equinoxe = round(levers.get("pension_mode", 0.0)) in (1, 3)
        return Package(
            levers=applied,
            vat_points=vat * ramp,
            vat_points_last_year=vat * ramp_before,
            csg_financing_points=csg * ramp,
            land_tax_md=self.financing["lvt_incremental"] * ramp * units(year),
            equinoxe_md=EQUINOXE_SAVINGS_MD * min(i / 10.0, 1.0) * units(year) if equinoxe else 0.0,
            equinoxe_progress=min(i / 10.0, 1.0),
            held_back_case=HELD_BACK_CASE,
            legal_age=self.request.legal_age,
            age_index_share=self.request.age_index_share,
            young_jobs=levers.get("emploi_jeunes", 0.0) > 0.0,
            contributions_cut_md=-self.static["cotis_patronales_delta"] * ramp * units(year),
            pay_rise_md=-self.static["cotis_patronales_delta"]
            * ramp
            * pass_through(year.year)
            * units(year),
            private_rent_change=private_rent_change(homes[0], year.year, *homes[1:]),
            home_prices={
                y: (1.0 + building_change(homes[0], y, *homes[1:])) * (1.0 + land_tax) - 1.0
                for y in range(TAX_IN_PRICES_FROM, year.year + 1)
            },
            land_tax_in_prices=land_tax if i else 0.0,
        )


def _spread(jobs_m: float, per_household: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Chance of the event in each household so that ``jobs_m`` million full-year jobs move."""
    available = float(np.sum(weights * per_household)) / 1e6
    if jobs_m <= 0.0 or available <= 0.0:
        return np.zeros(weights.size)
    return np.where(per_household > 0.0, min(jobs_m / available, 1.0), 0.0)


def later_retirement_share(e: Effects, accounts: SimulationResult) -> float:
    """The accounts set how much a later legal age saves; households say who retires later. Where the
    households save more than the accounts, each later retirement counts for less than one."""
    y = e.year
    found = y.total(e.reform.pensions - e.later.pensions) / y.law.growth.wages
    booked = accounts.pension_summary.rows[y.year - START_YEAR].age_effect_md
    return (
        float(np.clip(booked / current_euros(accounts, y.year) / found, 0.0, 1.0)) if found else 0.0
    )


def mix(e: Effects, g: Growth, p_later: float = 1.0) -> Mixed:
    year, w = e.year, e.year.weights
    ref = e.reform
    chance = _spread(g.jobs_unemployed, e.jobs_unemployed, w) + _spread(
        g.jobs_inactive, e.jobs_inactive, w
    )
    fewer = max(-g.jobs_unemployed, 0.0) + max(-g.jobs_inactive, 0.0)
    risk = _spread(fewer, e.jobs_at_risk, w)
    young = _spread(g.jobs_young, e.jobs_young, w)

    def change(o: Outcome, name: str) -> np.ndarray:
        return getattr(o, name) - getattr(ref, name)

    step = g.pay / 100.0 / WAGE_STEP
    more_capital = g.capital / 100.0 * e.capital
    d_age = {
        name: p_later * (getattr(e.later, name) - getattr(ref, name))
        for name in ("income", "taxes", "employer", "vat", "pensions")
    }
    growth = (
        chance * change(e.one_more_job, "receipts")
        + risk * change(e.one_job_less, "receipts")
        + young * change(e.young_job, "receipts")
        + step * change(e.pay_up, "receipts")
        + CAPITAL_TAX_RATE * more_capital
    )
    paid = CAPITAL_TAX_RATE * more_capital + sum(
        times * (change(o, "taxes") + change(o, "vat"))
        for times, o in (
            *((chance, e.one_more_job), (risk, e.one_job_less), (step, e.pay_up)),
            (young, e.young_job),
        )
    )
    evenly = change(e.pay_up, "receipts") / WAGE_STEP + CAPITAL_TAX_RATE * e.capital
    pay_mass = PAY_OF_EMPLOYEES_MD * year.law.growth.wages  # billions of units
    # A cut in employers' contributions: what reaches pay is taxed as pay, the rest as profits
    more_pay = year.total(year.by_household(e.raised_pay))
    pay_taxes = year.total(ref.receipts - e.before_pay.receipts)
    kept = e.contributions_cut - more_pay - year.total(ref.employer - e.before_pay.employer)
    # Later retirement: taxes on the work done. The accounts already take off the tax lost on the
    # pensions saved (21 %), and the benefits paid instead
    age_taxes = year.total(d_age["taxes"] + d_age["employer"] + d_age["vat"])
    receipts = {
        "growth": year.total(growth) + PROFIT_TAX_RATE * pay_mass * g.pay_behind / 100.0,
        "contributions_cut": pay_taxes + PROFIT_TAX_RATE * kept,
        "later_retirement": age_taxes - BENEFIT_TAX_RETURN_SHARE * year.total(d_age["pensions"]),
        "rents": e.landlords_receipts,
        "unemployment_benefit": -(1.0 - BENEFIT_TAX_RETURN_SHARE)
        * year.total(
            _spread(g.uncounted_jobs, e.jobs_unemployed, w) * change(e.one_more_job, "unemployment")
        ),
    }
    return Mixed(
        d_pay=step * change(e.pay_up, "income"),
        d_jobs=chance * change(e.one_more_job, "income")
        + risk * change(e.one_job_less, "income")
        + young * change(e.young_job, "income"),
        d_capital=(1.0 - CAPITAL_TAX_RATE) * more_capital,
        d_age=d_age["income"],
        d_age_pensions=d_age["pensions"],
        p_job=chance,
        p_lose=risk,
        p_young=young,
        p_later=p_later,
        receipts=receipts,
        shared_evenly=year.total(evenly) / 100.0,
        growth_taxes=year.total(paid + d_age["taxes"] + d_age["vat"]),
    )


class Households:
    """The population under the law, and what each package does to it (kept between bands)."""

    def __init__(self, future: Future) -> None:
        self.years, self.people = dict(future.years), future.people
        first = self.years[START_YEAR]
        scale = household_vat_scale(first)
        _ = first.rent, first.repayment  # set ``first.rent_scales`` and ``first.loan_scale``
        for year in self.years.values():
            year.vat_scale, year.rent_scales = scale, first.rent_scales
            year.loan_scale = first.loan_scale
        self._effects: dict[tuple, Effects] = {}
        self._yields: dict[tuple, float] = {}

    def effects(self, year: int, package: Package) -> Effects:
        key = (year, repr(package))
        if key not in self._effects:
            self._effects[key] = compute_effects(self.years[year], package)
        return self._effects[key]

    def forget(self) -> None:
        self._effects.clear()

    def land_tax_swap(self, scenario: float) -> float:
        """What a home pays more each year, per euro of its value, once the land tax replaces the
        present property taxes and transfer duties (spread over the years). First year, owners whose only
        property is their home. The file counts less property than Insee for the same land: the part
        of land is brought to Insee's."""
        if not scenario:
            return 0.0
        key = ("land_tax_swap", scenario, START_YEAR)
        if key not in self._yields:
            y = self.years[START_YEAR]
            pop = y.law.pop

            def home(x: np.ndarray) -> np.ndarray:
                return np.bincount(pop.ff_to_hh, weights=x.astype(float), minlength=y.n)

            main = home(pop.patrimoine_immobilier_rp)
            only = pop.is_owner & (home(pop.patrimoine_immobilier_autre) <= 0.05 * main)
            value, land = main * only, pop.valeur_terrain_imposable.astype(float) * only
            taxes = y.run(tax_reform({"lvt_scenario": scenario})).property_taxes
            more = y.total((taxes - y.base.property_taxes) * only)
            self._yields[key] = more / y.total(land) * LAND_IN_HOMES if value.any() else 0.0
        return self._yields[key]

    def _yield(self, lever: str, setting: float, year: int) -> float:
        """What a lever alone brings from these households, as a share of all pay."""
        key = (lever, setting, year)
        if key not in self._yields:
            y = self.years[year]
            if lever == "tva_normal":
                got = setting * vat_per_point(y)
            elif lever == "travail_assurance_chomage":
                pop = y.law.pop
                o = y.run(
                    allocation_chomage_brute=pop.allocation_chomage_brute * (1.0 + setting / 100.0)
                )
                got = y.base.income - o.income
            else:
                o = y.run(tax_reform({lever: setting}))
                got = o.receipts - y.base.receipts
            self._yields[key] = y.total(got) / y.law.growth.wages
        return self._yields[key]

    def yield_ratios(self, levers: Mapping[str, float]) -> dict[str, list[float]]:
        """Yield of each lever relative to the first year, year by year."""
        wanted = {k: levers[k] for k, none in _LAW_LEVERS.items() if levers.get(k, none) != none}
        # VAT and CSG may be raised only to finance a tax cut
        for k in ("tva_normal", "csg_activite_delta"):
            wanted[k] = levers.get(k) or 1.0
        out = {}
        for lever, setting in wanted.items():
            first = self._yield(lever, setting, START_YEAR)
            by_year = {y: self._yield(lever, setting, y) / first for y in self.years}
            out[lever] = interpolate(by_year)
        return out


def solve(request: SimulationRequest, households: Households) -> LinkResult:
    """The accounts with what households send back."""
    if request.ai_enabled:
        raise ValueError("Gains from AI are not reform gains: households are not linked to them")
    reference = run_simulation(reference_request_for(request), age_panel=False)
    scenario = Scenario(request)

    def accounts(feedback: HouseholdFeedback) -> SimulationResult:
        return run_simulation(
            request, reference_result=reference, households=feedback, age_panel=False
        )

    swap = households.land_tax_swap(request.levers.get("lvt_scenario", 0.0))
    ratios = households.yield_ratios(request.levers) if any(request.levers.values()) else {}
    first_pass = accounts(HouseholdFeedback(yield_ratio=ratios))
    effects = {
        y: households.effects(y, scenario.package(year, swap))
        for y, year in households.years.items()
    }
    growth = {
        y: scenario.growth(first_pass, y, year.workers_m) for y, year in households.years.items()
    }
    mixed = {
        y: mix(e, growth[y], later_retirement_share(e, first_pass)) for y, e in effects.items()
    }
    # Taxes, less benefits, from one more % of GDP shared evenly, in the first year: what the accounts
    # already hold. The growth brought by newcomers stays there
    per_pct = mixed[START_YEAR].shared_evenly
    already, receipts = {}, {}
    for y, year in households.years.items():
        newcomers = float(scenario.lasting["immigration_selection"][y - START_YEAR])
        already[y] = per_pct * (growth[y].gdp - newcomers)
        found = sum(mixed[y].receipts.values()) / year.law.growth.wages
        receipts[y] = (found - already[y]) * current_euros(first_pass, y)
    result = accounts(HouseholdFeedback(ratios, interpolate(receipts)))
    return LinkResult(
        request=request,
        accounts=result,
        without_households=accounts(NO_FEEDBACK),
        reference=reference,
        growth=growth,
        mixed=mixed,
        effects=effects,
        scenario=scenario,
        already_counted=already,
        yield_ratios=ratios,
        receipts_md=receipts,
        loan_rates=(payment_factors(reference, reference), payment_factors(result, reference)),
    )
