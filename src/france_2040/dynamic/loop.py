"""The circle: accounts -> growth -> jobs and pay -> households -> taxes and benefits -> accounts.

What stays from the published accounts: the no-reform path, the first-year yield of each lever, the
size of each growth effect, the balance gained when growth is shared evenly, and the multiplier.
What households change, year by year (``macro/household_feedback.py``):

1. ``yield_ratio``: the yield of each lever as the population ages;
2. ``growth_receipts_md``: who gets the jobs and the pay, hence how much growth brings in;
3. ``demand_weight``: whose income falls, hence how much demand falls.

(2) and (3) depend on GDP and jobs, which depend on them: the calculation is repeated until GDP and
debt stop moving."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

import numpy as np

from france_2040.config import END_YEAR, GDP_2025_MD, START_YEAR
from france_2040.macro.growth_effects import (
    CHANNELS,
    JOBS_CHANNEL,
    build_up_share,
    growth_effects_pct,
    jobs_effects_pct,
)
from france_2040.macro.household_feedback import NO_FEEDBACK, HouseholdFeedback
from france_2040.macro.tax_financing import params_for
from france_2040.parameters import (
    EMPLOYER_SSC_WAGE_PASS_THROUGH,
    EQUINOXE_SAVINGS_MD,
    REFERENCE_LEGAL_AGE,
    SHARED_YIELD_TO_2026,
)
from france_2040.shared_assumptions import shared_value
from france_2040.simulator import (
    SimulationRequest,
    SimulationResult,
    _estimate_lever_impacts_2026_md,
    reference_request_for,
    run_simulation,
)

from .effects import WAGE_STEP, Effects, Package, compute_effects, tax_reform, vat_per_point
from .law import Outcome, Year
from .parameters import (
    CAPITAL_PER_GDP,
    CAPITAL_TAX_RATE,
    HELD_BACK_AT_WORK,
    NEW_JOBS_FROM_UNEMPLOYMENT,
    OUTPUT_OF_NEW_JOBS,
    PASS_THROUGH_FIRST_YEARS,
    PASS_THROUGH_YEARS,
    PAY_AFTER_PRODUCTIVITY,
    PAY_SHARE_OF_GDP,
    PROFIT_TAX_RATE,
    SPENT_BY_TENTH,
)

YEARS = tuple(range(START_YEAR, END_YEAR + 1))
# Years for which the law is applied; the others are interpolated
EVAL_YEARS = (2026, 2030, 2035, 2040, 2045, 2050, 2056)
MAX_ROUNDS = 12
TOLERANCE_PCT = 0.002  # of GDP, largest change of GDP or debt between two rounds

# How each lever's lasting effect on GDP reaches people. ``age_legal`` is computed person by person
# and ``immigration_selection`` goes to newcomers: neither raises the pay of those described here.
_HOURS = (
    *("cotis_patronales_delta", "smic_rgdu_slope"),
    *("tva_normal", "csg_activite_delta", "ir_bareme_delta"),
)
_PRODUCTIVITY = ("logement_offre_plu", "is_impots_prod", "energie_deregulation")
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


@dataclass(frozen=True)
class Mixed:
    """Expected changes by household once growth and events are weighted by their chance."""

    d_pay: np.ndarray  # change of income from growth, by household
    d_jobs: np.ndarray
    d_capital: np.ndarray
    d_age: np.ndarray  # later retirement
    p_job: np.ndarray
    p_lose: np.ndarray
    growth_receipts: float  # billions of the year's units, unemployment benefit left out
    shared_evenly: float  # the same if all pay and capital income rose by the same %
    age_receipts: float
    age_pensions: float
    kept_at_work_k: float  # thousands of people at work instead of retired
    growth_taxes: float  # taxes, employees' contributions and VAT in ``growth_receipts``


@dataclass
class LoopResult:
    request: SimulationRequest
    accounts: SimulationResult  # with households
    without_households: SimulationResult
    reference: SimulationResult
    feedback: HouseholdFeedback
    rounds: int
    largest_change_pct: float
    converged: bool
    growth: dict[int, Growth]
    mixed: dict[int, Mixed]
    effects: dict[int, Effects]
    notes: dict[str, float] = field(default_factory=dict)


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


def current_euros(year: Year, accounts: SimulationResult) -> float:
    """Current euros for one unit of ``Year``: both keep the same share of GDP."""
    nominal = accounts.apu_rows[year.year - START_YEAR].yb_md
    return nominal / (GDP_2025_MD * year.law.growth.wages)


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
        self.static, self.financing = impacts[0], impacts[5]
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

    def growth(self, accounts: SimulationResult, year: Year) -> Growth:
        i = year.year - START_YEAR
        rows = accounts.apu_rows
        workers = float(np.sum(year.weights * year.workers)) / 1e6
        gains = np.sum([self.lasting[k] for k in _PRODUCTIVITY], axis=0) + [
            r.ai_tfp_level_pct for r in rows
        ]
        hours = float(sum(self.lasting[k][i] for k in _HOURS))
        jobs = {k: float(v[i]) for k, v in self.jobs.items()}
        per_pct = workers / 100.0 / shared_value(OUTPUT_OF_NEW_JOBS)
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
            capital=CAPITAL_PER_GDP * (hours + float(gains[i]) + sum(jobs.values()) + demand),
            jobs_unemployed=per_pct * unemployed + through_jobs * workers / 100.0,
            jobs_inactive=per_pct * (sum(jobs.values()) - unemployed),
        )

    def package(self, year: Year) -> Package:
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
        equinoxe = round(levers.get("pension_mode", 0.0)) in (1, 3)
        return Package(
            levers=applied,
            vat_points=vat * ramp,
            vat_points_last_year=vat * ramp_before,
            csg_financing_points=csg * ramp,
            land_tax_md=self.financing["lvt_incremental"] * ramp * units(year),
            equinoxe_md=EQUINOXE_SAVINGS_MD * min(i / 10.0, 1.0) * units(year) if equinoxe else 0.0,
            legal_age=levers.get("age_legal", REFERENCE_LEGAL_AGE),
            pay_rise_pct=-levers.get("cotis_patronales_delta", 0.0)
            * ramp
            * pass_through(year.year),
        )


def _spread(jobs_m: float, per_household: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Chance of the event in each household so that ``jobs_m`` million full-year jobs move."""
    available = float(np.sum(weights * per_household)) / 1e6
    if jobs_m <= 0.0 or available <= 0.0:
        return np.zeros(weights.size)
    return np.where(per_household > 0.0, min(jobs_m / available, 1.0), 0.0)


def mix(e: Effects, g: Growth) -> Mixed:
    year, w = e.year, e.year.weights
    ref = e.reform
    chance = _spread(g.jobs_unemployed, e.jobs_unemployed, w) + _spread(
        g.jobs_inactive, e.jobs_inactive, w
    )
    fewer = max(-g.jobs_unemployed, 0.0) + max(-g.jobs_inactive, 0.0)
    risk = _spread(fewer, e.jobs_at_risk, w)

    def change(o: Outcome, name: str) -> np.ndarray:
        return getattr(o, name) - getattr(ref, name)

    step = g.pay / 100.0 / WAGE_STEP
    more_capital = g.capital / 100.0 * e.capital
    d_age = {
        name: e.held_back
        * (
            HELD_BACK_AT_WORK * change(e.later_at_work, name)
            + (1.0 - HELD_BACK_AT_WORK) * change(e.later_on_benefit, name)
        )
        for name in ("income", "receipts", "pensions")
    }
    receipts = (
        chance * change(e.one_more_job, "receipts")
        + risk * change(e.one_job_less, "receipts")
        + step * change(e.pay_up, "receipts")
        + CAPITAL_TAX_RATE * more_capital
    )
    paid = CAPITAL_TAX_RATE * more_capital + sum(
        times * (change(o, "taxes") + change(o, "vat"))
        for times, o in ((chance, e.one_more_job), (risk, e.one_job_less), (step, e.pay_up))
    )
    evenly = change(e.pay_up, "receipts") / WAGE_STEP + CAPITAL_TAX_RATE * e.capital
    pay_mass = shared_value(PAY_SHARE_OF_GDP) * year.law.growth.wages  # billions of units
    profits = PROFIT_TAX_RATE * pay_mass * g.pay_behind / 100.0
    return Mixed(
        d_pay=step * change(e.pay_up, "income"),
        d_jobs=chance * change(e.one_more_job, "income") + risk * change(e.one_job_less, "income"),
        d_capital=(1.0 - CAPITAL_TAX_RATE) * more_capital,
        d_age=d_age["income"],
        p_job=chance,
        p_lose=risk,
        growth_receipts=year.total(receipts) + profits,
        shared_evenly=year.total(evenly) / 100.0,
        age_receipts=year.total(d_age["receipts"]),
        age_pensions=year.total(d_age["pensions"]),
        kept_at_work_k=1e6 * HELD_BACK_AT_WORK * year.total(e.held_back),
        growth_taxes=year.total(paid),
    )


class Households:
    """The population under the law, and what each package does to it (kept between bands)."""

    def __init__(self, years: Mapping[int, Year]) -> None:
        self.years = dict(years)
        self._effects: dict[tuple, Effects] = {}
        self._yields: dict[tuple, float] = {}

    def effects(self, year: int, package: Package) -> Effects:
        key = (year, repr(package))
        if key not in self._effects:
            self._effects[key] = compute_effects(self.years[year], package)
        return self._effects[key]

    def forget(self) -> None:
        self._effects.clear()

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


def _demand_weight(e: Effects, households_md: float, package_md: float) -> float:
    """Demand lost per euro taken, relative to the same euro taken evenly from all incomes."""
    year = e.year
    tenth = np.minimum((10.0 * year.rank).astype(int), 9)
    spent = np.asarray(SPENT_BY_TENTH)[tenth]
    taken = e.base.income - e.reform.income
    evenly = float(np.sum(year.weights * e.base.income * spent)) / float(
        np.sum(year.weights * e.base.income)
    )
    if abs(households_md) < 1.0 or abs(package_md) < 1.0:
        return 1.0
    own = float(np.sum(year.weights * taken * spent)) / float(np.sum(year.weights * taken))
    share = float(np.clip(households_md / package_md, 0.0, 1.0))
    return float(np.clip(1.0 + share * (own / evenly - 1.0), 0.5, 1.5))


def solve(request: SimulationRequest, households: Households) -> LoopResult:
    """Repeat accounts and households until they agree."""
    reference = run_simulation(reference_request_for(request), age_panel=False)
    scenario = Scenario(request)

    def accounts(feedback: HouseholdFeedback) -> SimulationResult:
        return run_simulation(
            request, reference_result=reference, households=feedback, age_panel=False
        )

    effects = {
        y: households.effects(y, scenario.package(year)) for y, year in households.years.items()
    }
    ratios = households.yield_ratios(request.levers) if any(request.levers.values()) else {}
    alone = accounts(NO_FEEDBACK)
    result, feedback = alone, NO_FEEDBACK
    growth: dict[int, Growth] = {}
    mixed: dict[int, Mixed] = {}
    first_mix = None
    change, rounds = np.inf, 0
    while change > TOLERANCE_PCT and rounds < MAX_ROUNDS:
        rounds += 1
        receipts, weight = {}, {}
        for y, year in households.years.items():
            e, i = effects[y], y - START_YEAR
            growth[y] = scenario.growth(result, year)
            mixed[y] = mix(e, growth[y])
            if first_mix is None:
                first_mix = mixed[y].shared_evenly / (GDP_2025_MD / 100.0)
            nominal = current_euros(year, result)
            # Balance gained per euro of GDP when growth is shared evenly, in the first year: that is
            # what the accounts already hold. Growth of newcomers and later retirement stay there too
            counted = first_mix * _shared_growth(growth[y], scenario, i) / 100.0 * GDP_2025_MD
            receipts[y] = nominal * (mixed[y].growth_receipts - counted * year.law.growth.wages)
            row = result.apu_rows[i]
            taken = nominal * year.total(e.base.income - e.reform.income)
            weight[y] = _demand_weight(e, taken, row.ex_ante_md + row.financement_md)
        feedback = HouseholdFeedback(ratios, interpolate(receipts), interpolate(weight))
        new = accounts(feedback)
        change = max(
            max(
                100.0 * abs(a.gdp_md / b.gdp_md - 1.0),
                100.0 * abs(a.debt_md - b.debt_md) / a.gdp_md if a.debt_pct_gdp < 250.0 else 0.0,
            )
            for a, b in zip(new.apu_rows, result.apu_rows, strict=True)
        )
        result = new
    return LoopResult(
        request=request,
        accounts=result,
        without_households=alone,
        reference=reference,
        feedback=feedback,
        rounds=rounds,
        largest_change_pct=float(change),
        converged=change <= TOLERANCE_PCT,
        growth=growth,
        mixed=mixed,
        effects=effects,
    )


def _shared_growth(g: Growth, scenario: Scenario, i: int) -> float:
    """GDP gain, in %, that reaches the households described (not newcomers nor later retirement)."""
    elsewhere = sum(float(scenario.lasting[k][i]) for k in ("age_legal", "immigration_selection"))
    return g.gdp - elsewhere
