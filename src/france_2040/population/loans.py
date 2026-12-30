"""Home loans: who repays, how much and until when.

A loan starts when a household buys (``homes``) and its yearly payment is then fixed in euros, so prices and pay
make it lighter every year. Living standard, as Insee defines it, does not take off these payments; results are also
given after them. Nothing else in the simulation depends on loans. Sources and limits: docs/HOME_LOANS.md.

[read] = the passage or table was read; [extract] = read in a search extract; [assumption] = no source."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from france_2040.config import REF_INFLATION

from .draws import happens
from .households import NONE, Population

# Share of owners who still repay the loan on their main home, by age: under 40, 40-49, 50-64, 65 and over. Our
# calculation from Insee, Revenus et patrimoine des ménages 2024, sheet 2.8, as in policyengine-fr [read]
AGES = (40, 50, 65)
STILL_REPAYING = (0.918, 0.778, 0.310, 0.043)
# Payments, share of the income of those who repay (Insee Première n° 2128, housing survey 2023-2024) [extract]
SHARE_OF_INCOME = 0.176
# 1 % more income, 0.87 % more payment. Calculated from the housing cost ratios of the four quarters of
# owners who repay (43.8 to 23.9 %) less those of owners who do not (23.8 to 7.1 %): 20 % of income in the
# poorest quarter, 17 % in the richest (Insee, 2022, 8242367) [extract]
RISES_WITH_INCOME = 0.87
# Years from purchase to the last payment, evenly spread. New loans last 22 years and 8 months (Banque de France,
# September 2026) [extract]; many are repaid early. Set so that the shares by age above hold in later years
YEARS = (11, 28)
LAST_AGE = 75  # nobody repays later, and nobody borrows in the five years before [assumption]
FIRST_AGE = 22
# Part of the price that is borrowed: loans of 191,000 € on average, down payments under 40,000 € (Banque de France,
# 2026) [extract]. Buyers put in the same amount when prices fall, so the loan bears the whole fall
BORROWED_PART = 0.83
PAST_PAY_GROWTH = 0.005  # a year, on top of prices [assumption]


def _years(pop: Population, rng: np.random.Generator) -> np.ndarray:
    drawn = rng.integers(YEARS[0], YEARS[1] + 1, pop.n)
    return np.clip(np.minimum(drawn, LAST_AGE - pop.age_a), 1, None)


@dataclass(frozen=True)
class Loans:
    """Payment in the year of purchase for an average income, in 2026 euros at the pay of 2026."""

    payment: float
    income: float

    def at_purchase(self, income: np.ndarray, growth: float) -> np.ndarray:
        place = np.maximum(income, 1.0) / (self.income * growth)
        return self.payment * growth * place**RISES_WITH_INCOME

    @classmethod
    def of(cls, pop: Population) -> Loans:
        """From a population whose loans are known."""
        repays = pop.repayment > 0.0
        if not repays.any():  # only in small test populations
            return cls(0.0, 1.0)
        mean = pop.total(pop.income * repays) / pop.total(repays * 1.0)
        return cls(pop.total(pop.repayment) / pop.total(_shape(pop, mean)), mean)

    def next_year(self, pop: Population, buys: np.ndarray, growth: float) -> None:
        """Payments lose a year of inflation, loans end, buyers borrow. In place."""
        rng = np.random.default_rng([pop.year, 7])
        pop.repayment = pop.repayment / (1.0 + REF_INFLATION)
        new = self.at_purchase(pop.income, growth)
        buys = buys & (pop.age_a < LAST_AGE - 5)
        pop.repayment[buys] = new[buys]
        pop.bought[buys] = pop.year
        pop.loan_until[buys] = pop.year + _years(pop, rng)[buys] - 1
        over = ~pop.owner.astype(bool) | (pop.loan_until < pop.year)
        clear(pop, over)


def _shape(pop: Population, mean: float) -> np.ndarray:
    """Payments today, up to a factor: incomes were lower at purchase, and inflation has worked since."""
    since = np.where(pop.bought == NONE, 0, pop.year - pop.bought)
    worn = ((1.0 + PAST_PAY_GROWTH) * (1.0 + REF_INFLATION)) ** -since.astype(float)
    return Loans(1.0, mean).at_purchase(pop.income, 1.0) * worn * (pop.bought != NONE)


def start_loans(pop: Population) -> None:
    """Loans of the first year, in place."""
    rng = np.random.default_rng([pop.year, 7])
    group = np.searchsorted(AGES, pop.age_a, side="right")
    repays = np.zeros(pop.n, bool)
    for g, share in enumerate(STILL_REPAYING):
        repays |= happens(share * (pop.owner.astype(bool) & (group == g)), pop.weight, rng)
    years = _years(pop, rng)
    since = rng.random(pop.n) * np.minimum(years, np.maximum(pop.age_a - FIRST_AGE, 1))
    pop.bought = np.where(repays, pop.year - since.astype(int), NONE)
    pop.loan_until = np.where(repays, pop.bought + years - 1, NONE)
    shape = _shape(pop, 1.0)
    paid = SHARE_OF_INCOME * pop.total(pop.income * repays)
    pop.repayment = shape * paid / max(pop.total(shape), 1e-9)


def clear(pop: Population, who: np.ndarray) -> None:
    pop.repayment[who] = 0.0
    pop.bought[who] = NONE
    pop.loan_until[who] = NONE
