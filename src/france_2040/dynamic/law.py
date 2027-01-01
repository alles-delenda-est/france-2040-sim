"""The law of policyengine-fr on the simulated population of any year to 2056.

Amounts are in 2026 euros and most thresholds and benefits stay as they are, since the law raises them with
prices; ``wage_rules`` gives the exceptions. Two other rules can be chosen (``build_years``). When everything
follows pay, amounts are taken net of the growth of pay and turned back into 2026 euros at the end
(``Year.euros``)."""

from __future__ import annotations

import copy
import dataclasses
from collections.abc import Mapping
from dataclasses import dataclass
from functools import cached_property
from typing import TYPE_CHECKING, Literal

import numpy as np

from france_2040.config import START_YEAR
from france_2040.parameters import SHARED_YIELD_TO_2026
from france_2040.population.dynamics import CURRENT_LAW, simulate
from france_2040.population.export import SEED, columns
from france_2040.population.households import Population, build_population
from france_2040.population.loans import BORROWED_PART
from france_2040.population.loans import SHARE_OF_INCOME as SHARE_REPAID
from france_2040.tax_benefit.policyengine_bridge import _compose_reforms

from .cases import add_cases, settle
from .parameters import SMIC_GROSS_YEAR_2025
from .pay import PayGrowth, follow_minimum_wage, spread_pay
from .rents import rent_scales, rents_paid

if TYPE_CHECKING:
    from policyengine_fr.population import SyntheticFrancePopulation

LAW_YEAR = 2025  # last year whose law is complete in policyengine-fr
# Cap in the 2027 budget law, from incomes of 2026 (the no-reform deficits count the draft's 3,000)
NO_REFORM_LAW = {"pension_allowance_cap_eur": 1_000.0 / SHARED_YIELD_TO_2026}
_AMOUNTS = (
    *("wage", "pension", "jobless", "child_wage", "child_pension"),
    *("property", "land", "financial_wealth", "capital_income", "rents"),
)

# What households pay and receive, as policyengine-fr names it
TAXES = (
    *("impot_revenu", "cehr", "pfu_ir", "ifi", "ps_patrimoine"),
    *("csg_activite", "crds_activite", "csg_retraite", "csg_chomage", "cotisations_salariales"),
    *("taxe_fonciere", "thrs", "droits_mutation_annualises", "taxe_valeur_sol"),
)
PROPERTY_TAXES = ("taxe_fonciere", "thrs", "droits_mutation_annualises", "taxe_valeur_sol", "ifi")
BENEFITS = (
    *("allocations_familiales", "allocation_soutien_familial", "complement_familial"),
    *("paje_base", "allocation_rentree_scolaire", "rsa", "prime_activite", "aspa", "aah", "apl"),
)


@dataclass(frozen=True)
class Outcome:
    """One application of the law: yearly amounts by household, in the units of ``Year``."""

    income: np.ndarray  # disposable income; with a reform, less what a VAT rise costs
    vat: np.ndarray  # received by the public accounts
    taxes: np.ndarray  # paid by households, employees' contributions included
    employer: np.ndarray  # employers' contributions, net of reliefs
    benefits: np.ndarray
    property_taxes: np.ndarray
    pensions: np.ndarray
    unemployment: np.ndarray

    @property
    def receipts(self) -> np.ndarray:
        """What the public accounts receive net of benefits; pensions and unemployment benefit,
        followed separately, are left out."""
        return self.taxes + self.employer + self.vat - self.benefits


class Year:
    """The population of one year and the law applied to it."""

    def __init__(
        self,
        year: int,
        law: SyntheticFrancePopulation,
        euros: float,
        people: Population,
        social_tenant: np.ndarray,
        moves: Mapping[str, float] | None = None,
        pay: float = 1.0,
        wage: PayGrowth | None = None,
    ) -> None:
        self.year, self.law = year, law
        # Law without reform this year: ``moves`` holds what does not follow the other thresholds
        self.no_reform_law = NO_REFORM_LAW | dict(moves or {})
        self.pay = pay  # real pay in ``law``'s units, 1 when thresholds follow pay
        # Growth of pay since 2026 by multiple of the minimum wage, in the same units
        self.pay_at = wage or (lambda multiple: np.full_like(np.asarray(multiple, float), pay))
        self.smic = SMIC_GROSS_YEAR_2025 * self.no_reform_law.get("smic_growth", 1.0)
        self.social_tenant = social_tenant & ~law.pop.is_owner
        self.private_tenant = ~social_tenant & ~law.pop.is_owner
        self.rent_scales: tuple[float, float] | None = None  # those of the base year
        self.loan_scale: float | None = None  # that of the base year
        self.people = people  # the same households, before the law's own adjustments
        self.euros = euros  # 2026 euros for one unit of ``law``'s amounts
        pop = law.pop
        self.persons = pop.persons.astype(float)
        self.uc = pop.uc.astype(float)
        self.weights = np.asarray(law.weights, dtype=float)
        self.student = pop.is_student
        self.vat_per_point: np.ndarray | None = None  # filled by ``effects.vat_per_point``
        self.vat_scale = 1.0  # set by ``loop.Households``

    @property
    def n(self) -> int:
        return self.weights.size

    def by_household(self, person_values: np.ndarray) -> np.ndarray:
        pop = self.law.pop
        return np.bincount(pop.ind_to_hh, weights=person_values, minlength=self.n)

    def total(self, household_values: np.ndarray) -> float:
        """National total, billions of the year's units."""
        return float(np.sum(self.weights * household_values)) / 1e9

    def run(self, reform=None, **changed: np.ndarray) -> Outcome:
        """Apply the law, reformed or not, after replacing some of the persons' inputs."""
        law = self.law
        if changed:
            law = copy.copy(law)
            law.pop = dataclasses.replace(
                law.pop,
                **{k: np.asarray(v).astype(getattr(law.pop, k).dtype) for k, v in changed.items()},
            )
        a = law.evaluate(reform).household_arrays

        def add(names: tuple[str, ...]) -> np.ndarray:
            return np.sum([a[x] for x in names], axis=0)

        return Outcome(
            income=a["revenu_disponible"],
            vat=a["vat"],
            taxes=add(TAXES),
            employer=a["cotisations_patronales_nettes"],
            benefits=add(BENEFITS),
            property_taxes=add(PROPERTY_TAXES),
            pensions=a["pensions_brutes"],
            unemployment=a["are_brute"],
        )

    @cached_property
    def base(self) -> Outcome:
        return self.run(_compose_reforms(self.no_reform_law)[0])

    @cached_property
    def workers(self) -> np.ndarray:
        """People in work during the year, by household."""
        return self.by_household((self.law.pop.salaire_brut > 0.0).astype(float))

    @property
    def workers_m(self) -> float:
        return float(np.sum(self.weights * self.workers)) / 1e6

    @cached_property
    def rent(self) -> np.ndarray:
        """Rent paid by each household without reform (``rents.py``)."""
        # Units in which income keeps its share of pay, whatever the thresholds follow
        growth = (1.0 + CURRENT_LAW.real_wage_growth) ** (self.year - START_YEAR)
        unit = growth * SHARED_YIELD_TO_2026 / self.euros
        income = (self.base.income + self.base.property_taxes) / unit
        who = (income, self.private_tenant, self.social_tenant)
        if self.rent_scales is None:
            self.rent_scales = rent_scales(*who, self.student, self.weights)
        return unit * rents_paid(*who, self.rent_scales)

    @cached_property
    def repayment(self) -> np.ndarray:
        """Payments of each household on the loan for its main home (``population/loans.py``)."""
        growth = (1.0 + CURRENT_LAW.real_wage_growth) ** (self.year - START_YEAR)
        # Typical households, after the others, have no loan
        paid = np.zeros(self.n)
        paid[: self.people.n] = self.people.repayment / growth
        if self.loan_scale is None:
            income = self.base.income + self.base.property_taxes
            self.loan_scale = (
                SHARE_REPAID * self.total(income * (paid > 0.0)) / max(self.total(paid), 1e-9)
            )
        return growth * SHARED_YIELD_TO_2026 / self.euros * self.loan_scale * paid

    def repayment_at_prices(self, changes: Mapping[int, float]) -> np.ndarray:
        """The same if homes had cost less or more in some years: ``changes``, as shares, by year of
        purchase. The payment is fixed on the day of purchase, so owners who bought before pay the same."""
        change = self.by_purchase(changes, 0.0)
        return self.repayment * np.maximum(1.0 + change / BORROWED_PART, 0.0)

    def by_purchase(self, values: Mapping[int, float], otherwise: float) -> np.ndarray:
        """The value of the year in which each household bought its home."""
        out = np.full(self.n, otherwise)
        out[: self.people.n] = [values.get(int(y), otherwise) for y in self.people.bought]
        return out

    @cached_property
    def rank(self) -> np.ndarray:
        """Place of each household by living standard without reform, 0 to 1, counted in persons."""
        w = self.weights * self.persons
        order = np.argsort(self.standard, kind="stable")
        out = np.empty(self.n)
        out[order] = (np.cumsum(w[order]) - 0.5 * w[order]) / w.sum()
        return out

    @cached_property
    def standard(self) -> np.ndarray:
        """Living standard without reform, as Insee ranks it: before property taxes."""
        return (self.base.income + self.base.property_taxes) / self.uc


def _mean_pension(cols: dict[str, np.ndarray]) -> float:
    paid = [(cols["weight"] * cols[f"pension_{p}"], cols[f"pension_{p}"] > 0.0) for p in "ab"]
    return sum(m.sum() for m, _ in paid) / sum(cols["weight"][has].sum() for _, has in paid)


@dataclass(frozen=True)
class Future:
    """France without reform."""

    years: dict[int, Year]  # under the law, for the years asked
    people: dict[int, Population]  # every year
    summary: list[dict[str, float]]  # every year


def _is_amount(column: str) -> bool:
    return column.startswith(_AMOUNTS)


def wage_rules(year: int) -> dict[str, float]:
    """What grows faster than prices by law, relative to prices: the social security ceiling follows average
    pay; the minimum wage gets at least half of the gain in workers' real hourly pay (Insee, definition of the
    SMIC). Discretionary rises ("coups de pouce") are left out."""
    real, years = CURRENT_LAW.real_wage_growth, year - START_YEAR
    return {"pass_growth": (1.0 + real) ** years, "smic_growth": (1.0 + 0.5 * real) ** years}


Indexation = Literal["pay", "prices", "law"]


def build_years(
    years: tuple[int, ...],
    *,
    seed: int = 1,
    with_cases: bool = True,
    indexation: Indexation = "law",
) -> Future:
    """The population of each year under the law.

    ``with_cases``: add the typical households (``cases.py``).
    ``indexation``: what tax thresholds and benefits follow until 2056. "law" (default) gives each its own
    rule: prices, but pay for the social security ceiling and prices plus half of real pay for the minimum
    wage. "pay" keeps taxes at their share of GDP; "prices" moves everything with prices."""
    start: Population = build_population(SEED)
    summary, kept = simulate(
        start, max(years), CURRENT_LAW, seed=seed, keep_years=range(START_YEAR, max(years) + 1)
    )
    first = columns(start)
    if with_cases:
        first = add_cases(first, 1.0)
    base = _on(first, None)
    out: dict[int, Year] = {}
    for year in years:
        growth = (1.0 + CURRENT_LAW.real_wage_growth) ** (year - START_YEAR)
        cols = columns(kept[year])
        if with_cases:
            cols = add_cases(cols, growth)
        cols = {k: v / growth if _is_amount(k) else v for k, v in cols.items()}
        law = base if year == START_YEAR else _on(cols, base)
        euros, pay, moves, wage = growth, 1.0, {}, None
        if indexation != "pay" and year != START_YEAR:
            law = _on({k: v * euros if _is_amount(k) else v for k, v in cols.items()}, base)
            euros, pay = 1.0, euros
            if indexation == "law":
                moves = wage_rules(year)
            wage = follow_minimum_wage(law, growth, moves.get("smic_growth", 1.0))
            law = copy.copy(law)
            law.pop = spread_pay(law.pop, wage, growth)
        if with_cases:
            pension = _mean_pension(cols) / _mean_pension(first)
            law = copy.copy(law)
            law.pop = settle(law.pop, pay, pension * pay, wage)
        social = cols["social_tenant"].astype(bool)
        out[year] = Year(
            year, law, euros * SHARED_YIELD_TO_2026, kept[year], social, moves, pay, wage
        )
    return Future(out, kept, summary)


def _on(cols: dict[str, np.ndarray], start) -> SyntheticFrancePopulation:
    from policyengine_fr.population import SyntheticFrancePopulation

    return SyntheticFrancePopulation(LAW_YEAR, households=cols, start=start)
