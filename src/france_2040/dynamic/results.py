"""Tables of results: income by tenth, age and type of household, inequality, winners and losers.

A household where a job may be gained or lost counts for several each with its chance."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from france_2040.config import START_YEAR

from .cases import CASES
from .effects import Effects
from .link import Mixed

PARTS = ("impots_directs", "tva", "pensions", "age_legal", "prestations", "salaires_emplois")
PARTS += ("loyers_recus",)
SAME_WITHIN_PCT = 1.0
TYPES = {
    "seul": (0, 6),
    "monoparental": (1,),
    "couple_sans_enfant": (2, 7),
    "couple_1_2": (3,),
    "couple_3_plus": (4,),
}
AGES = {"moins_30": (18, 30), "30_49": (30, 50), "50_64": (50, 65), "65_plus": (65, 200)}


def _quantile(x: np.ndarray, w: np.ndarray, q: float) -> float:
    order = np.argsort(x, kind="stable")
    cum = np.cumsum(w[order])
    return float(x[order][min(np.searchsorted(cum, q * cum[-1]), x.size - 1)])


def _gini(x: np.ndarray, w: np.ndarray) -> float:
    order = np.argsort(x, kind="stable")
    x, w = x[order], w[order]
    share = np.concatenate([[0.0], np.cumsum(w * x) / np.sum(w * x)])
    return float(1.0 - np.sum(w / w.sum() * (share[1:] + share[:-1])))


def situations(e: Effects, m: Mixed) -> list[tuple[np.ndarray, np.ndarray]]:
    """(chance, change of income against no reform) of each situation, by household."""
    always = e.reform.income - e.base.income + m.d_pay + m.d_capital
    moved = e.later.income != e.reform.income
    events = [(m.p_job, e.one_more_job), (m.p_lose, e.one_job_less), (m.p_later * moved, e.later)]
    if m.p_young.any():
        events.append((m.p_young, e.young_job))
    none = np.clip(1.0 - np.sum([p for p, _ in events], axis=0), 0.0, 1.0)
    return [(none, always)] + [(p, always + o.income - e.reform.income) for p, o in events]


LoanRates = tuple[dict[int, float], dict[int, float]]


def after_rent(e: Effects, m: Mixed, rates: LoanRates | None = None) -> dict:
    """Living standard once rent, or the payment on the home loan, is paid, in 2026 euros, by person. Students
    living alone are left out, as in the median before rent. Part of a loan payment is saving: owners are
    richer in the end, which this does not show. ``rates``: option in which the rates of home loans follow
    those of the State (``home_prices.payment_factors``); without it, they stay those of 2026."""
    y, pop, home = e.year, e.year.law.pop, e.year.law.pop.ind_to_hh
    counted = (y.weights >= 1.0) & ~y.student
    paid_before, paid_now = y.repayment, e.repayment
    if rates is not None:
        paid_before, paid_now = (
            x * y.by_purchase(f, 1.0) for x, f in zip((paid_before, paid_now), rates, strict=True)
        )
    before = (e.base.income - y.rent - paid_before) / y.uc
    saved = y.rent - e.rent + paid_before - paid_now
    cases = [(p, before + (d + saved) / y.uc) for p, d in situations(e, m)]

    def median(rows: list[tuple[np.ndarray, np.ndarray]], who: np.ndarray) -> float:
        x = np.concatenate([v[who] for _, v in rows])
        weight = np.concatenate([(p * y.weights * y.persons)[who] for p, _ in rows])
        return round(_quantile(x, weight, 0.5) * y.euros)

    def better(who: np.ndarray) -> float:
        """Share of these people whose income after rent rises by more than 1 %, in %."""
        here = who & (y.weights >= 1.0)[home]
        count = np.bincount(home[here], weights=y.weights[home][here], minlength=y.n)
        return 100.0 * float(
            sum(np.sum(count * p * (x > before + 0.01 * np.maximum(before, 1.0))) for p, x in cases)
            / count.sum()
        )

    one = [(np.ones(y.n), before)]
    adults = pop.age >= 18
    # The same change for every private tenant
    private = y.private_tenant & (y.rent > 0.0)
    paid = max(float(y.rent[private].sum()), 1.0)
    # Those who buy after the first year and still repay: the only ones whose payment can change
    buyers = np.zeros(y.n, bool)
    buyers[: y.people.n] = (y.people.bought > START_YEAR) & (y.people.repayment > 0.0)
    property_owned = y.people.total(y.people.property_value) / 1e9
    return {
        "median_ref": median(one, counted),
        "median": median(cases, counted),
        "median_tenants_ref": median(one, counted & ~pop.is_owner),
        "median_tenants": median(cases, counted & ~pop.is_owner),
        "under_40_better_off_pct": round(better(adults & (pop.age < 40)), 1),
        "median_buyers_ref": median(one, counted & buyers) if buyers.any() else None,
        "median_buyers": median(cases, counted & buyers) if buyers.any() else None,
        "home_price_change_pct": round(100.0 * e.home_price_change, 1),
        "home_price_land_tax_pct": round(100.0 * e.land_tax_in_prices, 1),
        "saved_by_buyers_md": round(y.total(paid_before - paid_now) * y.euros, 2),
        "property_value_change_md": round(e.home_price_change * property_owned),
        "private_rent_change_pct": round(100.0 * float(e.rent[private].sum() / paid - 1.0), 1),
        "saved_by_tenants_md": round(y.total(y.rent - e.rent) * y.euros, 1),
    }


def income_table(e: Effects, m: Mixed, rates: LoanRates | None = None) -> dict:
    """One year of one package, in 2026 euros."""
    y = e.year
    pop = y.law.pop
    people = y.weights * y.persons
    known = y.weights >= 1.0  # typical households are shown apart
    parts = {
        k: e.parts[k] for k in ("impots_directs", "tva", "pensions", "prestations", "loyers_recus")
    }
    parts["age_legal"] = m.d_age
    parts["salaires_emplois"] = e.parts["salaires_emplois"] + m.d_pay + m.d_jobs + m.d_capital
    change = np.sum(list(parts.values()), axis=0)

    def row(id_: str, who: np.ndarray, w: np.ndarray, at: Callable = lambda x: x) -> dict:
        w = np.where(who, w, 0.0)
        total = w.sum()

        def mean(household_values: np.ndarray) -> float:
            return float(np.sum(w * at(household_values / y.uc)) / total)

        before = mean(y.standard * y.uc)
        return {
            "id": id_,
            "n": int(np.count_nonzero(w)),
            "income_ref": round(before * y.euros),
            "income": round((before + mean(change)) * y.euros),
            "change_pct": round(100.0 * mean(change) / before, 2),
            "parts_pct": {k: round(100.0 * mean(parts[k]) / before, 2) for k in PARTS},
        }

    tenth = np.minimum((10.0 * y.rank).astype(int), 9)
    by_tenth = [row(f"D{d + 1}", known & (tenth == d), people) for d in range(10)]
    by_tenth += [
        row("top_1", known & (y.rank >= 0.99), people),
        row("top_0_1", known & (y.rank >= 0.999), people),
    ]
    home = pop.ind_to_hh
    by_age = [
        row(
            k,
            (pop.age >= lo) & (pop.age < hi) & known[home],
            y.weights[home],
            lambda x: x[home],
        )
        for k, (lo, hi) in AGES.items()
    ]
    by_type = [
        row(k, known & np.isin(pop.household_type, types), people) for k, types in TYPES.items()
    ]

    # Inequality and poverty as Insee measures them: before property taxes, students living alone
    # left out. The median and poverty at a fixed line: after all taxes, for the reforms move
    # property taxes too
    counted = known & ~y.student
    before = y.standard[counted]
    before_net = (e.base.income / y.uc)[counted]
    w = people[counted]
    property_change = e.reform.property_taxes - e.base.property_taxes
    after, after_net, chance, moved = [], [], [], []
    for p, d in situations(e, m):
        after.append(before + ((d + property_change) / y.uc)[counted])
        after_net.append(before_net + (d / y.uc)[counted])
        moved.append(100.0 * (d / y.uc)[counted] / np.maximum(before_net, 1.0))
        chance.append(w * p[counted])
    after, after_net, chance, moved = map(np.concatenate, (after, after_net, chance, moved))
    line_before = 0.6 * _quantile(before, w, 0.5)
    line_after = 0.6 * _quantile(after, chance, 0.5)
    fixed_line = 0.6 * _quantile(before_net, w, 0.5)
    everyone = chance.sum()

    def share(who: np.ndarray) -> float:
        return round(100.0 * float(np.sum(chance[who])) / float(everyone), 1)

    return {
        "after_rent": after_rent(e, m),
        **({"after_rent_if_rates_follow": after_rent(e, m, rates)} if rates else {}),
        "by_tenth": by_tenth,
        "by_age": by_age,
        "by_type": by_type,
        "median_ref": round(_quantile(before_net, w, 0.5) * y.euros),
        "median": round(_quantile(after_net, chance, 0.5) * y.euros),
        "mean_change_household_eur": round(
            float(np.sum(y.weights * change * known) / np.sum(y.weights * known)) * y.euros
        ),
        "gini_ref": round(_gini(before, w), 4),
        "gini": round(_gini(after, chance), 4),
        "poverty_ref_pct": round(100.0 * float(np.sum(w[before < line_before]) / w.sum()), 2),
        "poverty_pct": round(100.0 * float(np.sum(chance[after < line_after]) / everyone), 2),
        "poverty_fixed_ref_pct": round(
            100.0 * float(np.sum(w[before_net < fixed_line]) / w.sum()), 2
        ),
        "poverty_fixed_pct": round(
            100.0 * float(np.sum(chance[after_net < fixed_line]) / everyone), 2
        ),
        "gain_pct": share(moved > SAME_WITHIN_PCT),
        "lose_pct": share(moved < -SAME_WITHIN_PCT),
        "same_pct": share(np.abs(moved) <= SAME_WITHIN_PCT),
    }


def case_incomes(e: Effects, m: Mixed) -> list[dict[str, float]]:
    """Yearly disposable income of each typical household, after what a VAT rise costs it."""
    y, n = e.year, e.year.n
    out = []
    for i in range(n - len(CASES), n):
        change = e.reform.income[i] - e.base.income[i] + m.d_pay[i] + m.d_capital[i]
        out.append(
            {
                "year": y.year,
                "income_ref": round(e.base.income[i] * y.euros),
                "income": round((e.base.income[i] + change) * y.euros),
            }
        )
    return out
