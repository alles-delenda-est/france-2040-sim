"""Who leaves for retirement when, and what another legal age changes.

Checked against figures that were used to set the model (shares retired at the end of 2024) and against
figures that were not: COR's mean ages by generation, and runs of Insee's Destinie 2 code.
"""

from __future__ import annotations

import numpy as np
import pytest

from france_2040.config import GDP_2026_MD
from france_2040.population import build_population, simulate
from france_2040.population import retirement as R
from france_2040.population import tables as T
from france_2040.population.dynamics import DynamicsSettings

N = 6_000
EVERYONE = R.even_careers((np.arange(N) + 0.5) / N)
SIDES = ("a", "b")
YEARS = {
    "2033-37": (2033, 2035, 2037),
    "2043-47": (2043, 2045, 2047),
    "2053-57": (2053, 2055, 2056),
}
# Our runs of the Destinie 2 code published by Insee, not Insee's results (destinie-test-engine,
# results/legal_age.json): change in pension spending, points of GDP, and accepted gap
DESTINIE = {
    65.0: {
        "2033-37": (-0.1765, 0.0265),
        "2043-47": (-0.1603, 0.0241),
        "2053-57": (-0.1061, 0.0159),
    },
    63.0: {"2033-37": (0.1300, 0.0195), "2043-47": (0.1273, 0.0191), "2053-57": (0.0867, 0.0130)},
}


@pytest.fixture(scope="module")
def runs():
    """Three runs; a smaller pool of candidates than the published population, for speed."""
    pop = build_population(n_candidates=800_000, n_common=100_000)
    keep = sorted({2026, 2027, *(y for ys in YEARS.values() for y in ys)})
    return [simulate(pop, 2056, seed=s, keep_years=keep)[1] for s in (1, 2, 3)]


def ages(woman: bool, generation: int, legal: float = 64.0, **kw) -> tuple[np.ndarray, np.ndarray]:
    return R.retirement(EVERYONE, np.full(N, woman), np.full(N, generation), legal, **kw)


@pytest.mark.parametrize("woman", [True, False])
def test_shares_retired_by_age_are_those_published(woman):
    share = [np.mean(ages(woman, 2024 - a)[0] <= a + R.birthday(EVERYONE)) for a in range(59, 71)]
    goal = T.value("retired_women_2024" if woman else "retired_men_2024")
    assert np.max(np.abs(share - goal)) < 0.04
    assert np.mean(np.abs(share - goal)) < 0.015


def test_mean_age_by_generation_follows_cor_s_projection():
    """COR, June 2026, figure 4.5: not used to set the model."""
    cor = {
        1960: 62.44,
        1964: 63.22,
        1966: 63.70,
        1968: 64.06,
        1970: 64.18,
        1975: 64.51,
        1980: 64.44,
    }
    for generation, goal in cor.items():
        got = np.mean([ages(w, generation)[0].mean() for w in (True, False)])
        assert got == pytest.approx(goal, abs=0.40), generation


def test_a_later_legal_age_never_brings_a_departure_forward():
    for w in (True, False):
        for generation in (1966, 1975, 1990):
            before = ages(w, generation, 60.0)[0]
            for legal in (61.0, 62.5, 64.0, 65.0, 67.0, 68.0):
                now = ages(w, generation, legal)[0]
                assert np.all(now >= before - 1e-9), (generation, legal)
                before = now
        assert np.array_equal(ages(w, 1964)[0], ages(w, 1964, 67.0)[0])  # born too early


def test_who_waits_is_decided_by_careers():
    """One more year: nobody unfit for work nor in a hazardous job. Long careers aside, about
    three people in ten: IPP finds 60 % of the 52 % without a long career, for the 2010 reform."""
    held = []
    for w in (True, False):
        now, route = ages(w, 1975)
        later = ages(w, 1975, 65.0, long_careers_move=False)[0]
        moved = later > now + 1e-9
        assert not np.any(moved & np.isin(route, (R.EARLY, R.UNFIT, R.LONG_CAREER, R.AT_67)))
        assert np.all(moved[route == R.AT_LEGAL_AGE])
        held.append(moved.mean())
    assert 0.22 < np.mean(held) < 0.40
    # Those with a long career have the years required, those who wait for 67 do not
    done = R.complete_career_age(EVERYONE, np.full(N, True), np.full(N, 1975))
    _, route = ages(True, 1975)
    assert done[route == R.LONG_CAREER].max() <= 64.0 and done[route == R.AT_67].min() >= 67.0


def test_pensions_by_route_are_those_published():
    """DREES, EIR 2020, born in 1953: mean pension of their own, both sexes together, against the
    mean. Not exact: the generation of 1960 and today's penalty are used here."""
    goal = {R.LONG_CAREER: 1.18, R.PENALTY: 0.65, R.AT_67: 0.55}
    total, people = np.zeros(7), np.zeros(7)
    for w, mean in ((True, T.PENSION_WOMEN_TO_MEN), (False, 1.0)):
        g, sex = np.full(N, 1960), np.full(N, w)
        age, route = R.retirement(EVERYONE, sex, g)
        f = R.pension_factor(age, route, R.complete_career_age(EVERYONE, sex, g), g, R.legal_age(g))
        total += np.bincount(route, f / f.mean() * mean, 7)
        people += np.bincount(route, minlength=7)
    relative = total / people / (total.sum() / people.sum())
    for route, value in goal.items():
        assert relative[route] == pytest.approx(value, abs=0.15), route


def test_no_jump_when_the_first_year_starts(runs):
    first, second = runs[0][2026], runs[0][2027]
    n = [p.total(p.retired_a * 1.0 + p.retired_b) for p in (first, second)]
    assert -100_000 < n[1] - n[0] < 400_000


def test_current_law_changes_nothing(runs):
    pop = runs[0][2045]
    c = R.legal_age_change(pop, 64.0)
    for f in ("retired", "pension", "wage", "jobless", "months"):
        for s in SIDES:
            assert np.array_equal(getattr(c, f"{f}_{s}"), getattr(pop, f"{f}_{s}")), f
    assert not np.any(c.status_a) and not np.any(c.other_benefit_b)


@pytest.mark.parametrize("legal", [63.0, 65.0])
def test_the_change_is_complete_and_repeatable(runs, legal):
    pop = runs[0][2045]
    before = {f: getattr(pop, f).copy() for f in ("pension_a", "retired_b", "wage_a")}
    c, again = (R.legal_age_change(pop, legal, 3) for _ in range(2))
    for f, x in before.items():
        assert np.array_equal(getattr(pop, f), x), f
    for s in SIDES:
        status, was = getattr(c, f"status_{s}"), getattr(pop, f"retired_{s}").astype(bool)
        assert np.array_equal(status, getattr(again, f"status_{s}"))
        now, moved = getattr(c, f"retired_{s}"), status != R.UNCHANGED
        assert np.array_equal(now != was, moved)
        for f in ("pension", "wage", "jobless", "other_benefit"):
            x = getattr(c, f"{f}_{s}")
            assert np.all(np.isfinite(x)) and np.all(x >= 0.0), f
        held = moved & ~now
        assert np.array_equal(getattr(c, f"wage_{s}")[held] > 0.0, status[held] == R.WORK)
        assert np.array_equal(getattr(c, f"jobless_{s}")[held] > 0.0, status[held] == R.UNEMPLOYED)
        assert not np.any(getattr(c, f"wage_{s}")[moved & now])
        if legal > 64.0:
            assert not np.any(moved & now)
        else:
            assert not np.any(held)
    assert c.apply(pop).total(c.pension_a) == pop.total(c.pension_a)


def test_what_people_held_back_do(runs):
    """Between half and three quarters work, in line with studies of the 2010 reform."""
    pop, share = runs[0][2035], {}
    for case in ("low", "central", "high"):
        s = R.legal_age_change(pop, 65.0, case=case).summary(pop)
        people = [s[k] for k in ("work", "unemployed", "other_benefit", "no_income")]
        share[case] = people[0] / sum(people)
        assert s["jobless_eur"] / s["unemployed"] == pytest.approx(19_400, rel=0.03)
    assert 0.50 < share["low"] < share["central"] < share["high"] < 0.85
    with pytest.raises(ValueError):
        R.legal_age_change(pop, 65.0, case="medium")
    with pytest.raises(ValueError):
        R.legal_age_change(pop, 72.0)


def test_pay_of_people_held_back(runs):
    """Insee, 2023: people paid at 55 and over earn 28,730 euros net a year, part time and part years
    included, that is about 40,000 gross in 2026 (x 1.32 x 1.06). Not used to set the model."""
    pop = runs[0][2035]
    c = R.legal_age_change(pop, 66.5)
    pay = people = part = 0.0
    for s in SIDES:
        at_work = getattr(c, f"status_{s}") == R.WORK
        w = pop.weight[at_work]
        pay += w @ getattr(c, f"wage_{s}")[at_work] / 1.007 ** (2035 - 2026)
        people += w.sum()
        full = R.last_pay(pop, s, R.situation(pop, s), 1.007 ** (2035 - 2026))[at_work]
        part += w @ (getattr(c, f"wage_{s}")[at_work] < 0.99 * full)
    assert pay / people == pytest.approx(40_000, rel=0.15)
    assert part / people == pytest.approx(0.30, abs=0.06)


def test_a_larger_rise_catches_more_people_per_year():
    """Each further year also holds back those who would have left during the year before."""
    shift = {}
    for legal in (65.0, 66.5):
        shift[legal] = np.mean(
            [(ages(w, 1975, legal)[0] - ages(w, 1975)[0]).mean() for w in (True, False)]
        )
    assert 2.5 * 1.1 < shift[66.5] / shift[65.0] < 2.5 * 1.4


def test_against_destinie(runs):
    """A legal age one year higher passes. One year lower passes in the first period only: afterwards
    this population loses too much of the cost (docs). The gap is stated here so that it is seen."""
    wages = {
        y: np.mean(
            [r[y].total(r[y].wage_a + r[y].wage_b + r[y].wage_children.sum(1)) for r in runs]
        )
        for y in (2026, *(y for ys in YEARS.values() for y in ys))
    }
    got = {}
    for legal, periods in DESTINIE.items():
        for period, (goal, gap) in periods.items():
            points = [
                R.legal_age_change(r[y], legal, ramp=2).summary(r[y])["pension_eur"]
                / (GDP_2026_MD * 1e9 * wages[y] / wages[2026])
                for r in runs
                for y in YEARS[period]
            ]
            got[legal, period] = 100.0 * np.mean(points)
            if legal > 64.0 or period == "2033-37":
                # Three runs, three years. Far ahead the starting population counts too: in 2053-57, four of them (five
                # runs each) give -0.095 to -0.137
                noise = 0.03 if period == "2053-57" else 0.02
                assert got[legal, period] == pytest.approx(goal, abs=gap + noise), (legal, period)
            else:
                assert 0.0 < got[legal, period] < goal, (legal, period)


def test_a_whole_run_gives_the_same_order_of_magnitude(runs):
    """The quick comparison on one population agrees with second simulations, on pensions paid before 68,
    where the reform acts. Those of older people only add noise: with them, this test failed on some
    processors, whose last decimals differ and send the two simulations apart at other places. Over 18
    other populations: 19 billion, give or take 1.6, for 18 with the quick comparison."""

    def before_68(amounts, people) -> float:
        paid = 0.0
        for side in ("a", "b"):
            young = getattr(people, f"age_{side}") < 68
            paid += people.total(getattr(amounts, f"pension_{side}") * young)
        return paid

    quick, slow = [], []
    settings = DynamicsSettings(legal_age=66.0)
    for seed, run in enumerate(runs, start=1):
        p = run[2037]
        q = simulate(run[2026], 2037, settings, seed=seed, keep_years=(2037,))[1][2037]
        quick.append(before_68(p, p) - before_68(R.legal_age_change(p, 66.0), p))
        slow.append(before_68(p, p) - before_68(q, q))
    assert np.mean(slow) == pytest.approx(np.mean(quick), rel=0.4)
