"""Households feed back into the public accounts (src/france_2040/dynamic, docs/DYNAMIC.md)."""

from __future__ import annotations

import dataclasses
import inspect

import numpy as np
import pytest

from france_2040.config import GDP_2025_MD
from france_2040.parameters import SHARED_YIELD_TO_2026
from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import SimulationRequest, run_simulation


def _request(name: str = "paquet_complet_2040", **changes) -> SimulationRequest:
    p = PRESET_BY_ID[name]
    return SimulationRequest(levers=p.levers, financement=p.financement, **changes)


# --- With the population ------------------------------------------------------------------------

population = pytest.importorskip("policyengine_fr.population")
_needs_later_years = pytest.mark.skipif(
    "households" not in inspect.signature(population.SyntheticFrancePopulation.__init__).parameters,
    reason="this policyengine-fr cannot take the population of a later year",
)


@pytest.fixture(scope="module")
def households():
    from france_2040.dynamic.law import build_years
    from france_2040.dynamic.link import Households

    future = build_years((2026, 2040))
    return Households(future), future.summary


@pytest.fixture(scope="module")
def full(households):
    from france_2040.dynamic.link import solve

    return solve(_request(), households[0])


@_needs_later_years
def test_receipts_reach_the_accounts_once(full):
    """Debt moves by what households send, with interest, and by the change of yields; no more."""
    from france_2040.macro.household_feedback import HouseholdFeedback

    e, m = full.effects[2040], full.mixed[2040]
    size = e.year.law.growth.wages
    row = full.accounts.apu_rows[14]
    sent = sum(m.receipts.values()) / size - full.already_counted[2040]
    assert full.receipts_md[2040] == pytest.approx(sent * row.yb_md / GDP_2025_MD, rel=1e-9)
    # One % of GDP shared evenly brings about what the accounts assume, less the taxes that are
    # neither on pay nor on capital income: between 0.3 and 0.436 % of GDP
    per_pct = full.already_counted[2040] / full.growth[2040].gdp
    assert 0.003 < per_pct / GDP_2025_MD < 0.00436
    # The same feedback by hand gives the same accounts; without it, debt differs
    without = run_simulation(
        full.request,
        reference_result=full.reference,
        households=HouseholdFeedback(full.yield_ratios),
        age_panel=False,
    )
    gap = without.apu_rows[14].debt_md - row.debt_md
    sums = 7.5 * full.receipts_md[2040]  # a straight line from 2026, in current euros
    assert sums < gap < 1.6 * sums  # interest


@_needs_later_years
def test_yield_follows_the_number_of_people_concerned(households, full):
    """Pension allowance: more pensioners, more yield, in line with total pensions."""
    from france_2040.dynamic.link import interpolate

    years = households[0].years
    pensions = {y: v.total(v.base.pensions) / v.law.growth.wages for y, v in years.items()}
    expected = interpolate({y: p / pensions[2026] for y, p in pensions.items()})[14]
    assert full.yield_ratios["ir_abattement_pensions"][14] == pytest.approx(expected, abs=0.12)


@_needs_later_years
def test_yield_of_unemployment_insurance_follows_the_benefits_paid(households, full):
    """It was measured against another law: 0.46 in 2056 instead of about 1, then 2.9 with another cap on the
    pension allowance, which has nothing to do with it."""
    years = households[0].years
    paid = {y: v.total(v.base.unemployment) / v.law.growth.wages for y, v in years.items()}
    ratio = full.yield_ratios["travail_assurance_chomage"][14]
    assert ratio == pytest.approx(paid[2040] / paid[2026], abs=0.1)


@_needs_later_years
def test_events_have_the_announced_size(households, full):
    """Jobs handed out are the jobs of the accounts; people kept at work are those of the law."""

    e, m, g = full.effects[2040], full.mixed[2040], full.growth[2040]
    w = e.year.weights
    given = float(np.sum(w * m.p_job * (e.jobs_unemployed + e.jobs_inactive))) / 1e6
    lost = float(np.sum(w * m.p_lose * e.jobs_at_risk)) / 1e6
    assert given - lost == pytest.approx(g.jobs_unemployed + g.jobs_inactive, rel=0.02)


@_needs_later_years
def test_later_retirement_reaches_the_law(households, full):
    """Pensions lost and work done under the law are those of population/retirement.py."""
    from france_2040.population.retirement import legal_age_change

    people = households[0].people[2040]
    found = legal_age_change(people, full.request.levers["age_legal"]).summary(people)
    e = full.effects[2040]
    pensions = e.year.total(e.later.pensions - e.reform.pensions) / e.year.total(e.base.pensions)
    assert pensions == pytest.approx(
        found["pension_eur"] / (people.total(people.pension_a) + people.total(people.pension_b)),
        rel=0.25,  # weights and the other pension measures differ
    )
    assert pensions < -0.01
    assert e.year.total(e.later.taxes + e.later.employer) > e.year.total(
        e.reform.taxes + e.reform.employer
    )


@_needs_later_years
def test_people_held_back_receive_the_pay_rise_too(households, full):
    """Those who work longer are paid like others: their pay carries the package's pay rise."""
    from france_2040.dynamic.effects import _with_legal_age
    from france_2040.dynamic.link import Scenario

    year = households[0].years[2040]
    package, pop = Scenario(full.request).package(year), year.law.pop
    pay = pop.salaire_brut.astype(float)
    inputs = (pop.pension_retraite.astype(float), pay, pop.allocation_chomage_brute.astype(float))
    without = _with_legal_age(year, package, *inputs, lambda x, months: x)["salaire_brut"]
    paid = _with_legal_age(year, package, *inputs, lambda x, months: 1.1 * x)["salaire_brut"]
    held_back = without != pay
    assert held_back.sum() > 30
    np.testing.assert_allclose(paid[held_back], 1.1 * without[held_back])
    np.testing.assert_array_equal(paid[~held_back], pay[~held_back])


@_needs_later_years
def test_cut_in_contributions_reaches_pay_slowly_and_in_part(households):
    from france_2040.dynamic.link import Scenario

    scenario = Scenario(_request("choc_offre_etat"))
    cut = -scenario.static["cotis_patronales_delta"]
    p = scenario.package(households[0].years[2040])
    assert 0.15 < p.pay_rise_md / p.contributions_cut_md < 0.5
    in_2026 = (
        p.contributions_cut_md * SHARED_YIELD_TO_2026 / households[0].years[2040].law.growth.wages
    )
    assert in_2026 == pytest.approx(cut, rel=1e-6)


@_needs_later_years
def test_vat_is_the_household_share_of_the_yield_in_the_accounts(households):
    from france_2040.dynamic.effects import vat_per_point
    from france_2040.macro.tax_financing import params_for

    year = households[0].years[2026]
    share = year.total(vat_per_point(year)) / params_for("tva").yield_md_per_pt_2025
    assert share == pytest.approx(0.758, abs=0.001)


@_needs_later_years
def test_nothing_changes_without_reform(households):
    from france_2040.dynamic.link import solve
    from france_2040.dynamic.results import income_table

    r = solve(_request("statu_quo"), households[0])
    assert r.accounts.apu_rows[-1].debt_pct_gdp == r.without_households.apu_rows[-1].debt_pct_gdp
    table = income_table(r.effects[2040], r.mixed[2040])
    assert all(row["change_pct"] == 0.0 for row in table["by_tenth"])
    assert table["same_pct"] == 100.0


@_needs_later_years
def test_growth_shared_evenly_adds_nothing_to_the_accounts(households, full):
    """The accounts already hold the taxes brought by growth: households only add what depends on
    who gets it."""
    from france_2040.dynamic.link import mix

    zero = dataclasses.replace(
        full.growth[2040],
        pay=0.0,
        capital=0.0,
        pay_behind=0.0,
        jobs_unemployed=0.0,
        jobs_inactive=0.0,
    )
    none = mix(full.effects[2040], zero)
    assert none.receipts["growth"] == pytest.approx(0.0, abs=1e-9)
    even = mix(full.effects[2040], dataclasses.replace(zero, gdp=1.0, pay=1.0, capital=1.0))
    assert even.receipts["growth"] == pytest.approx(even.shared_evenly, rel=1e-6)


@_needs_later_years
def test_causes_add_up_to_the_change(full):
    e = full.effects[2040]
    total = np.sum(list(e.parts.values()), axis=0)
    assert np.abs(total - (e.reform.income - e.base.income)).max() < 0.5  # euros a year


@_needs_later_years
def test_direction_of_each_part(full):
    from france_2040.dynamic.results import income_table

    t = income_table(full.effects[2040], full.mixed[2040])
    tenths = {r["id"]: r for r in t["by_tenth"]}
    # The VAT rise costs the poorest tenth more of its income than the richest
    assert tenths["D10"]["parts_pct"]["tva"] < 0.0
    ages = {r["id"]: r["parts_pct"] for r in t["by_age"]}
    # Pension cuts fall on the old, jobs and pay go to the young
    assert ages["65_plus"]["pensions"] < 10.0 * ages["30_49"]["pensions"] < 0.0
    assert ages["30_49"]["salaires_emplois"] > ages["65_plus"]["salaires_emplois"] > 0.0
    assert t["gain_pct"] + t["lose_pct"] + t["same_pct"] == pytest.approx(100.0, abs=0.2)


@_needs_later_years
def test_the_population_ages(households):
    first, last = households[1][0], households[1][-1]
    assert last["plus_65"] > first["plus_65"] + 0.03
    years = households[0].years
    old = {
        y: float(np.sum(v.weights[v.law.pop.ind_to_hh] * (v.law.pop.age >= 65)))
        for y, v in years.items()
    }
    assert old[2040] > 1.15 * old[2026]


@_needs_later_years
def test_typical_households_stay_the_same_household(households):
    """Without reform, only average pay moves."""
    from france_2040.dynamic.cases import CASES

    n = len(CASES)
    start, later = (households[0].years[y] for y in (2026, 2040))
    ratio = later.base.income[-n:] / start.base.income[-n:]
    # Benefits keep their value, pay rises, and pensions fall in between
    assert ratio.min() > 0.97
    assert ratio.max() < 1.01 * later.pay


@_needs_later_years
def test_average_of_draws():
    from france_2040.dynamic.cli import merge

    def part(change: float, stop: int | None) -> dict:
        row = {"id": "D1", "n": 100, "income_ref": 1000, "income": round(1000 + 10 * change)}
        table = {"by_tenth": [row | {"change_pct": change}], "by_age": [], "by_type": []}
        run = {
            "restructuring_year": stop,
            "path": [{"valid": stop is None}],
            "households": {"2040": table},
        }
        return {"meta": {"draws": 1}, "scenarios": {"a": {"bands": {"central": run}}}}

    out = merge([part(1.0, None), part(2.0, 2050)])
    run = out["scenarios"]["a"]["bands"]["central"]
    assert run["restructuring_year"] == 2050 and run["path"][0]["valid"] is False
    row = run["households"]["2040"]["by_tenth"][0]
    assert row["change_pct"] == pytest.approx(1.5) and row["change_spread"] == 1.0
    assert out["meta"]["draws"] == 2


@_needs_later_years
def test_every_band_stays_close_to_the_published_accounts(households, full):
    """Households change debt by a few points, whatever the band: 28 December 2026, a division by a
    number of jobs that can be zero sent the debt of the prudent band to 0."""
    from france_2040.dynamic.link import solve

    for band in ("prudent", "ambitieux"):
        r = solve(_request(band=band), households[0])
        gap = r.accounts.apu_rows[14].debt_pct_gdp - r.without_households.apu_rows[14].debt_pct_gdp
        assert abs(gap) < 10.0, band
        for name, value in r.mixed[2040].receipts.items():
            assert abs(value) < 45.0, (band, name)


@_needs_later_years
def test_nothing_happens_before_the_reform(full, households):
    """The first year is the same with and without reform, jobs and pay included."""
    from france_2040.dynamic.cli import package_result

    first = package_result(full, households[0].people)["path"][0]
    assert first["jobs_vs_ref_k"] == first["real_wage_vs_ref_pct"] == 0.0
    assert first["gdp_vs_ref_pct"] == 0.0 and first["household_taxes_vs_ref_md"] == 0.0


@_needs_later_years
def test_measures_for_the_under_25s_go_to_them(households):
    """Jobs from this lever go to people of 18 to 24, at low pay; the accounts pay for the measures."""
    from france_2040.dynamic.link import solve
    from france_2040.dynamic.results import income_table
    from france_2040.parameters import YOUTH_JOB_OUTPUT

    r = solve(SimulationRequest({"emploi_jeunes": 1.0}, {}, ai_enabled=False), households[0])
    e, m, g = r.effects[2040], r.mixed[2040], r.growth[2040]
    y, pop = e.year, e.year.law.pop
    assert g.jobs_young == pytest.approx(0.4 / 100 / YOUTH_JOB_OUTPUT * y.workers_m, rel=0.01)
    assert np.sum(y.weights * m.p_young * e.jobs_young) / 1e6 == pytest.approx(g.jobs_young)
    # One each, in homes where someone of that age lives
    young = y.by_household(((pop.age >= 18) & (pop.age < 25)).astype(float))
    assert np.all(young[e.jobs_young > 0] >= 1) and e.jobs_young.max() == 1.0
    assert not g.jobs_unemployed > 0.01 and not (m.p_young[e.jobs_young == 0] > 0).any()
    table = income_table(e, m)
    assert table["poverty_fixed_pct"] < table["poverty_fixed_ref_pct"]
    # They pay little tax: households send back less than the accounts expect from such growth
    assert sum(m.receipts.values()) / y.law.growth.wages < r.already_counted[2040]


@_needs_later_years
def test_each_threshold_follows_its_own_rule(households):
    """Prices for the income-tax scale, prices and half of real pay for the minimum wage, pay for the ceiling."""
    from policyengine_fr import CountryTaxBenefitSystem

    from france_2040.dynamic.law import wage_rules
    from france_2040.population.dynamics import CURRENT_LAW

    real = (1.0 + CURRENT_LAW.real_wage_growth) ** 14
    rules = wage_rules(2040)
    assert rules["pass_growth"] == pytest.approx(real)
    assert 1.0 < rules["smic_growth"] < rules["pass_growth"]
    assert households[0].years[2026].no_reform_law.keys().isdisjoint(rules)
    year = households[0].years[2040]
    assert year.pay == pytest.approx(real)

    from france_2040.tax_benefit.policyengine_bridge import _compose_reforms

    usual = CountryTaxBenefitSystem().parameters
    moved = _compose_reforms(year.no_reform_law)[0](CountryTaxBenefitSystem()).parameters

    def growth(path: str) -> float:
        got = []
        for node in (moved, usual):
            for name in path.split("."):
                node = getattr(node, name)
            got.append(node("2025-01-01"))
        return got[0] / got[1]

    assert growth("gov.urssaf.plafond_securite_sociale") == pytest.approx(rules["pass_growth"])
    assert growth("gov.smic.horaire_brut") == pytest.approx(rules["smic_growth"])
    assert growth("gov.dgfip.ir.plafond_quotient_familial.general") == pytest.approx(1.0)


@_needs_later_years
def test_typical_household_at_the_minimum_wage_stays_there(households):
    year = households[0].years[2040]
    from france_2040.dynamic.cases import CASES

    first = year.n - len(CASES)
    smic = [c.id for c in CASES].index("seul_smic")
    who = year.law.pop.ind_to_hh == first + smic
    assert year.law.pop.salaire_brut[who].max() == pytest.approx(year.smic, rel=1e-4)


@_needs_later_years
def test_pay_of_the_months_gained(households):
    """People on benefit or working part of the year gain months paid 1.3 minimum wages on average."""
    from france_2040.dynamic import effects as E
    from france_2040.dynamic.parameters import NEW_JOB_PAY_UNEMPLOYED_SMIC as MEAN

    year = households[0].years[2026]
    n = year.law.pop.age.size
    rng = np.random.default_rng(1)
    own, missing = rng.uniform(5_000.0, 90_000.0, n), rng.uniform(0.1, 1.0, n)
    gain = rng.random(n) < 0.3
    pay = own * E._to_mean_new_pay(year, own, missing, gain)
    w = (missing * year.weights[year.law.pop.ind_to_hh])[gain]
    assert np.average(pay[gain], weights=w) == pytest.approx(MEAN * year.smic, rel=0.01)
    assert E._to_mean_new_pay(year, own, missing, np.zeros(n, bool)) == 1.0
