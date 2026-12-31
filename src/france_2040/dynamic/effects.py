"""What a package of reforms changes for each household, in a given year.

Jobs gained or lost fall on a few people, at random. Drawing them would make results by tenth jump. Here the law is applied to each household twice, with and without the event,
and the two are weighted by its chance: the expected value, without a draw.

Everything is computed on the SAME households with and without reform. The records of later years
come from the no-reform population: births, couples and savings do not respond to the package."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

import numpy as np

from france_2040.macro.tax_financing import params_for
from france_2040.parameters import (
    REFERENCE_LEGAL_AGE,
    VAT_HOUSEHOLD_SHARE,
    VAT_PUBLIC_BODIES_SHARE,
)
from france_2040.population.households import CHILD_PAY_UNDER_25
from france_2040.population.retirement import UNCHANGED, WORK, legal_age_change
from france_2040.tax_benefit.household_vat import indexation_rate
from france_2040.tax_benefit.pension_cuts import pension_losses
from france_2040.tax_benefit.policyengine_bridge import _compose_reforms

from .cases import published_equinoxe_cut
from .law import Outcome, Year
from .parameters import (
    BENEFIT_OF_FORMER_PAY,
    NEW_JOB_PAY_SMIC,
    NEW_JOB_PAY_SPREAD,
    NEW_JOB_PAY_UNEMPLOYED_SMIC,
    PASS_THROUGH_FULL_FROM_SMIC,
    SMIC_GROSS_YEAR_2025,
)
from .rents import RENTS_TO_PEOPLE

# Levers applied to people's pensions and unemployment benefit, not to the law
_ON_INPUTS = ("indexation_pensions", "travail_assurance_chomage")
WAGE_STEP = 0.02


@dataclass(frozen=True)
class Package:
    """What households meet in one year, with each measure at its state of progress that year.
    Amounts in billions of the units of ``Year``."""

    levers: Mapping[str, float]
    vat_points: float = 0.0  # lever and financing together
    vat_points_last_year: float = 0.0  # prices raise pensions a year later
    csg_financing_points: float = 0.0
    land_tax_md: float = 0.0  # extra land tax that finances tax cuts
    equinoxe_md: float = 0.0  # pensions saved by the Équinoxe 2025 brackets
    equinoxe_progress: float = 0.0  # 0 to 1
    legal_age: float = REFERENCE_LEGAL_AGE
    age_index_share: float = 0.0  # of the gains in life expectancy (macro/age_indexation.py)
    held_back_case: str = "central"  # how many people kept from retiring work
    contributions_cut_md: float = 0.0  # employers' contributions
    pay_rise_md: float = 0.0  # the part of that cut that reaches gross pay
    young_jobs: bool = False  # measures for the work of the under-25s
    private_rent_change: float = 0.0  # share, negative when more homes are built
    home_prices: Mapping[int, float] = field(default_factory=dict)  # the same for prices, each year
    land_tax_in_prices: float = 0.0  # the part of it due to land taxes


@dataclass(frozen=True)
class Effects:
    """Results by household, in the units of ``Year``. ``reform`` holds the measures themselves; the
    other outcomes add one event to it, to be weighted by its chance."""

    year: Year
    reform: Outcome
    one_more_job: Outcome
    jobs_unemployed: np.ndarray  # full-year jobs this stands for: on benefit, or part of the year
    jobs_inactive: np.ndarray  # the same for people out of work without benefit
    one_job_less: Outcome
    jobs_at_risk: np.ndarray
    young_job: Outcome  # one more job for someone under 25
    jobs_young: np.ndarray  # full-year jobs this stands for
    later: Outcome  # with the new legal age
    pay_up: Outcome  # all pay raised by ``WAGE_STEP``
    capital: np.ndarray  # capital income and rents
    parts: dict[str, np.ndarray]  # change of income by cause; adds up to ``reform``
    raised_pay: np.ndarray  # by person: gross pay added by lower employers' contributions
    contributions_cut: float  # billions
    before_pay: Outcome  # the reform without the pay rise from lower employers' contributions
    mean_pay_rise_pct: float  # that pay rise
    rent: np.ndarray  # rent paid with the reform
    repayment: np.ndarray  # payments on home loans with the reform
    home_price_change: float  # share, in the year itself
    land_tax_in_prices: float  # part of it due to land taxes
    landlords_receipts: float  # tax on rents that landlords no longer receive (negative), billions

    @property
    def base(self) -> Outcome:
        return self.year.base


def tax_reform(year: Year, levers: Mapping[str, float], csg_points: float = 0.0):
    kept = {k: v for k, v in levers.items() if k not in _ON_INPUTS and k != "tva_normal"}
    kept["csg_activite_delta"] = kept.get("csg_activite_delta", 0.0) + csg_points
    return _compose_reforms(year.no_reform_law | kept)[0]


def vat_per_point(year: Year) -> np.ndarray:
    """VAT paid by each household for one more point of the standard rate, on the same purchases.

    ``Year.vat_scale`` sets the total on what the accounts expect from households."""
    if year.vat_per_point is None:
        reform = _compose_reforms(year.no_reform_law | {"tva_normal": 1.0})[0]
        year.vat_per_point = year.run(reform).vat - year.base.vat
    return year.vat_scale * year.vat_per_point


def household_vat_scale(first: Year) -> float:
    """Households pay 75.8 % of what a point of VAT brings (DG Trésor; ``household_vat.py``). Their
    recorded spending gives less, as in every budget survey: one factor for all, kept every year."""
    expected = VAT_HOUSEHOLD_SHARE / (1.0 - VAT_PUBLIC_BODIES_SHARE)
    return expected * params_for("tva").yield_md_per_pt_2025 / first.total(vat_per_point(first))


def compute_effects(year: Year, package: Package) -> Effects:
    pop, base = year.law.pop, year.base
    levers = package.levers
    reform = tax_reform(year, levers, package.csg_financing_points)
    adult = np.isin(pop.role_men, ("personne_de_reference", "conjoint"))

    # Pay: part of a cut in employers' contributions, nothing at the minimum wage. ``pay_rise_md`` is
    # shared over all pay on purpose: what near-minimum pay does not receive stays in profits
    wage = pop.salaire_brut.astype(float)
    months = pop.mois_travailles.astype(float)
    full_year_pay = wage * 12.0 / np.maximum(months, 1.0)
    total_pay = max(year.total(year.by_household(wage)), 1e-9)

    def with_rise(pay: np.ndarray, months: np.ndarray) -> np.ndarray:
        times_minimum = pay * 12.0 / np.maximum(months, 1.0) / year.smic
        above = np.clip((times_minimum - 1.0) / (PASS_THROUGH_FULL_FROM_SMIC - 1.0), 0.0, 1.0)
        return pay * (1.0 + package.pay_rise_md / total_pay * above)

    raised = with_rise(wage, months)

    # Pensions: lower indexation, then the Équinoxe 2025 brackets. Unemployment benefit
    pension = pop.pension_retraite.astype(float)
    new_pension = pension * (1.0 + levers.get("indexation_pensions", 0.0) / 100.0)
    if package.equinoxe_md > 0.0:
        cut = pension_losses(
            pension,
            pop.age.astype(float),
            year.weights[pop.ind_to_hh],
            equinoxe_total_md=package.equinoxe_md,
        ).equinoxe
        cases = year.weights[pop.ind_to_hh] < 1.0
        cut = np.where(cases, published_equinoxe_cut(pension, package.equinoxe_progress), cut)
        new_pension = np.maximum(new_pension - cut, 0.0)
    benefit = pop.allocation_chomage_brute.astype(float)
    new_benefit = benefit * (1.0 + levers.get("travail_assurance_chomage", 0.0) / 100.0)

    # Lower private rents: tenants pay less (``rent`` below), landlords receive less. Housing benefit hardly
    # moves, because most rents are above its ceiling: left out
    rent, landlords = year.rent, {}
    taxed = year.run(reform, allocation_chomage_brute=new_benefit)
    after_rents = taxed
    if package.private_rent_change:
        saved = -package.private_rent_change * np.where(year.private_tenant, rent, 0.0)
        rent = rent - saved
        received = pop.revenus_fonciers_bruts.astype(float)
        total = float(np.sum(received * year.weights[pop.ff_to_hh])) / 1e9
        kept = max(1.0 - RENTS_TO_PEOPLE * year.total(saved) / max(total, 1e-9), 0.0)
        landlords = {"revenus_fonciers_bruts": received * kept}
        after_rents = year.run(reform, allocation_chomage_brute=new_benefit, **landlords)
    cut_pensions = year.run(
        reform, allocation_chomage_brute=new_benefit, pension_retraite=new_pension, **landlords
    )

    vat_cost = package.vat_points * vat_per_point(year)
    land = pop.valeur_terrain_imposable.astype(float)
    land_tax = package.land_tax_md * land / year.total(land)
    # Pensions and benefits then follow prices. The function gives the rate for a 2025 total; the
    # mass of pay brings it to the year
    follow = year.law.growth.wages * indexation_rate(
        cut_pensions.pensions + cut_pensions.benefits,
        year.weights,
        vat_points=package.vat_points_last_year,
    )

    def finish(o: Outcome) -> Outcome:
        """Add what the law above does not carry: the VAT rise, indexation, the extra land tax."""
        more = follow * (o.pensions + o.benefits)
        return Outcome(
            income=o.income + more - vat_cost - land_tax,
            vat=o.vat + vat_cost,
            taxes=o.taxes + land_tax,
            employer=o.employer,
            benefits=o.benefits * (1.0 + follow),
            property_taxes=o.property_taxes + land_tax,
            pensions=o.pensions * (1.0 + follow),
            unemployment=o.unemployment,
        )

    def run(**changed: np.ndarray) -> Outcome:
        inputs = {
            "salaire_brut": raised,
            "allocation_chomage_brute": new_benefit,
            "pension_retraite": new_pension,
            **landlords,
        }
        return finish(year.run(reform, **(inputs | changed)))

    before_pay = finish(cut_pensions)
    after = before_pay if package.pay_rise_md == 0.0 else run()

    # One more job in each household where someone could take one, one less where someone works
    gain, lose = _who_gains(year, adult), _who_loses(year, adult)
    former_pay = benefit * 12.0 / np.maximum(pop.mois_chomage, 1.0) / BENEFIT_OF_FORMER_PAY
    own_pay = np.where(wage > 0.0, full_year_pay, former_pay) ** NEW_JOB_PAY_SPREAD
    missing = np.where(wage > 0.0, 1.0 - months / 12.0, 1.0)
    new_job = NEW_JOB_PAY_SMIC * SMIC_GROSS_YEAR_2025 * year.pay_at(NEW_JOB_PAY_SMIC)
    new_pay = np.where(
        own_pay > 0.0, own_pay * _to_mean_new_pay(year, own_pay, missing, gain), new_job
    )
    new_pay = with_rise(np.maximum(new_pay, 0.5 * year.smic), np.full(wage.size, 12.0))
    more = run(
        salaire_brut=np.where(gain, raised + missing * new_pay, raised),
        mois_travailles=np.where(gain, 12.0, months),
        allocation_chomage_brute=np.where(gain, 0.0, new_benefit),
    )
    less = run(
        salaire_brut=np.where(lose, 0.0, raised),
        allocation_chomage_brute=np.where(lose, BENEFIT_OF_FORMER_PAY * raised, new_benefit),
        mois_chomage=np.where(lose, 12.0, pop.mois_chomage),
    )

    young, jobs_young = after, np.zeros(year.n)
    if package.young_jobs:
        # Pay of the working children of other households: ``CHILD_PAY_UNDER_25`` of the average
        who = _who_starts(year)
        first_job = (
            CHILD_PAY_UNDER_25
            * total_pay
            * 1e9
            / float(np.sum((wage > 0) * year.weights[pop.ind_to_hh]))
        )
        young = run(
            salaire_brut=np.where(who, np.maximum(raised, first_job), raised),
            mois_travailles=np.where(who, 12.0, months),
            allocation_chomage_brute=np.where(who, 0.0, new_benefit),
        )
        jobs_young = year.by_household(who.astype(float))

    later = after
    if package.legal_age != REFERENCE_LEGAL_AGE or package.age_index_share:
        later = run(**_with_legal_age(year, package, new_pension, raised, new_benefit, with_rise))

    benefits = taxed.benefits - base.benefits + taxed.unemployment - base.unemployment
    parts = {
        "impots_directs": taxed.income - base.income - benefits - land_tax,
        "prestations": benefits,
        "loyers_recus": after_rents.income - taxed.income,
        "pensions": cut_pensions.income - after_rents.income,
        "tva": before_pay.income - cut_pensions.income + land_tax,
        "salaires_emplois": after.income - before_pay.income,
    }
    unemployed = (benefit > 0.0) | (wage > 0.0)
    savings = (pop.revenus_capital + pop.revenus_capital_exoneres_ir).astype(float)
    rents = np.bincount(
        pop.ff_to_hh, weights=pop.revenus_fonciers_bruts.astype(float), minlength=year.n
    )
    return Effects(
        year=year,
        reform=after,
        one_more_job=more,
        jobs_unemployed=year.by_household(gain * unemployed * missing),
        jobs_inactive=year.by_household(gain * ~unemployed * missing),
        one_job_less=less,
        jobs_at_risk=year.by_household(lose.astype(float)),
        young_job=young,
        jobs_young=jobs_young,
        later=later,
        pay_up=run(salaire_brut=raised * (1.0 + WAGE_STEP)),
        capital=year.by_household(savings) + rents,
        parts=parts,
        raised_pay=raised - wage,
        contributions_cut=package.contributions_cut_md,
        before_pay=before_pay,
        mean_pay_rise_pct=100.0 * (year.total(year.by_household(raised)) / total_pay - 1.0),
        rent=rent,
        repayment=year.repayment_at_prices(package.home_prices),
        home_price_change=package.home_prices.get(year.year, 0.0),
        land_tax_in_prices=package.land_tax_in_prices,
        landlords_receipts=year.total(after_rents.receipts - taxed.receipts),
    )


def _one_per_household(year: Year, who: np.ndarray, order: np.ndarray) -> np.ndarray:
    """Among ``who``, one person in each household: the one with the lowest ``order``."""
    out = np.zeros(who.size, bool)
    idx = np.flatnonzero(who)
    if idx.size:
        home = year.law.pop.ind_to_hh
        ranked = idx[np.lexsort((order[idx], home[idx]))]
        out[ranked[np.concatenate([[True], np.diff(home[ranked]) > 0])]] = True
    return out


def _to_mean_new_pay(
    year: Year, own_pay: np.ndarray, missing: np.ndarray, gain: np.ndarray
) -> float:
    """Factor that brings the pay of the months gained to its published mean."""
    who = gain & (own_pay > 0.0)
    w = np.where(who, missing * year.weights[year.law.pop.ind_to_hh], 0.0)
    if w.sum() <= 0.0:
        return 1.0
    wanted = NEW_JOB_PAY_UNEMPLOYED_SMIC * SMIC_GROSS_YEAR_2025
    return wanted * year.pay_at(NEW_JOB_PAY_UNEMPLOYED_SMIC) * w.sum() / float(np.sum(w * own_pay))


def _who_gains(year: Year, adult: np.ndarray) -> np.ndarray:
    """Aged 20 to 61, out of work for all or part of the year, neither retired, disabled nor a
    student. In a couple, the one on unemployment benefit first."""
    pop = year.law.pop
    able = adult & (pop.age >= 20) & (pop.age < 62) & ~pop.is_retired & ~pop.handicap_aah
    able &= (pop.pension_invalidite <= 0.0) & ~pop.is_student[pop.ind_to_hh]
    idle = able & ((pop.salaire_brut <= 0.0) | (pop.mois_travailles < 12.0))
    return _one_per_household(year, idle, -(pop.allocation_chomage_brute > 0.0).astype(float))


def _who_starts(year: Year) -> np.ndarray:
    """Someone of 18 to 24 with no pay or a few weeks' pay in the year, students included, whether they live with
    their parents or not; one per household, those without any pay first."""
    pop = year.law.pop
    wage = pop.salaire_brut.astype(float)
    child = pop.role_men == "enfant"
    few_weeks = np.where(child, wage < 0.3 * year.smic, pop.mois_travailles < 6.0)
    able = (pop.age >= 18) & (pop.age < 25) & ~pop.handicap_aah & (pop.pension_invalidite <= 0.0)
    return _one_per_household(year, able & ((wage <= 0.0) | few_weeks), wage)


def _who_loses(year: Year, adult: np.ndarray) -> np.ndarray:
    """Employees working all year; in a couple, the lower paid."""
    pop = year.law.pop
    works = adult & (pop.salaire_brut > 0.0) & (pop.mois_travailles >= 12.0) & (pop.age < 62)
    return _one_per_household(year, works, pop.salaire_brut.astype(float))


def _with_legal_age(
    year: Year,
    package: Package,
    pension: np.ndarray,
    pay: np.ndarray,
    benefit: np.ndarray,
    with_rise: Callable[[np.ndarray, np.ndarray], np.ndarray],
) -> dict[str, np.ndarray]:
    """The persons' inputs under the package's legal age (population/retirement.py): some retire later
    and work, or live on a benefit until then; pensions follow the length of careers. ``with_rise``:
    pay for these months with the pay rise of the package, which they receive like others."""
    pop, people = year.law.pop, year.people
    change = legal_age_change(
        people,
        package.legal_age,
        case=package.held_back_case,
        index_share=package.age_index_share,
    )
    before = pop.pension_retraite.astype(float)
    kept_of_pension = np.divide(pension, before, out=np.ones(before.size), where=before > 0.0)
    out = {
        "pension_retraite": pension.copy(),
        "salaire_brut": pay.copy(),
        "allocation_chomage_brute": benefit.copy(),
        "mois_travailles": pop.mois_travailles.astype(float),
        "is_retired": pop.is_retired.copy(),
    }
    known = pop.ind_to_hh < people.n  # typical households are left out
    for side, role in (("a", "personne_de_reference"), ("b", "conjoint")):
        i = np.flatnonzero(known & (pop.role_men == role))
        h = pop.ind_to_hh[i]

        def here(name: str, side=side, h=h) -> tuple[np.ndarray, np.ndarray]:
            """Without and with the new age, in the file's amounts."""
            return (
                getattr(people, f"{name}_{side}")[h].astype(float),
                getattr(change, f"{name}_{side}")[h].astype(float),
            )

        def scale(law: np.ndarray, name: str) -> float:
            """From the file's amounts to those of the law."""
            total = sum(float(getattr(people, f"{name}_{s}").sum()) for s in "ab")
            adults = known & np.isin(pop.role_men, ("personne_de_reference", "conjoint"))
            return float(law[adults].sum()) / total

        status = getattr(change, f"status_{side}")[h]
        moved = status != UNCHANGED
        old, new = here("pension")
        out["pension_retraite"][i] += (new - old) * scale(before, "pension") * kept_of_pension[i]
        at_work = status == WORK
        worked = here("wage")[1][at_work] * scale(pop.salaire_brut.astype(float), "wage")
        out["salaire_brut"][i[at_work]] = with_rise(worked, np.full(worked.size, 12.0))
        out["mois_travailles"][i[moved]] = 12.0
        paid = here("jobless")[1] + getattr(change, f"other_benefit_{side}")[h]
        out["allocation_chomage_brute"][i[moved]] = paid[moved] * scale(
            pop.allocation_chomage_brute.astype(float), "jobless"
        )
        out["is_retired"][i] = getattr(change, f"retired_{side}")[h]
    out["pension_retraite"] = np.maximum(out["pension_retraite"], 0.0)
    return out
