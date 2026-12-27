"""Panel top tail calibrated to DGFiP (review 2026-12-22): capital income (PFU base) and its
concentration, and IFI payers and tax by bracket. Fast: no policyengine-fr run.

Worked examples of the IFI formula (CGI art. 977, as policyengine-fr computes it):

| net taxable base | IFI                                                              |
|------------------|------------------------------------------------------------------|
| 1.30 M EUR       | 0 (taxable only above 1.3 M EUR)                                 |
| 1.35 M EUR       | 0.5 % x 500k + 0.7 % x 50k = 2,850 - decote (17,500 - 1.25 % x 1.35M = 625) = 2,225 |
| 3 M EUR          | 2,500 + 8,890 + 1 % x 430k = 15,690                              |
| 12 M EUR         | 2,500 + 8,890 + 24,300 + 62,500 + 1.5 % x 2M = 128,190           |
"""

from __future__ import annotations

import numpy as np
import pytest

from france_2040.adapters import PublishedTablesAdapter
from france_2040.panel.generator import (
    _calibrate_capital_income,
    _calibrate_rental_income,
    _compress_top_wages,
    _split_real_estate_and_financial_wealth,
    build_synthetic_panel,
)
from france_2040.tax_benefit.policyengine_bridge import (
    _IFI_BRACKETS,
    _ifi_due,
    _ifi_taxable_bases,
    _property_tax_inputs,
)

TARGETS = PublishedTablesAdapter().load_tables().macro_targets_2026


@pytest.fixture(scope="module")
def panel():
    return build_synthetic_panel()


def _gross_income_fractile(panel):
    gross = panel.salaire_brut + panel.pension_retraite + panel.revenus_capital
    gross = gross + panel.revenus_fonciers
    o = np.argsort(gross, kind="mergesort")
    below = np.empty(gross.size)
    below[o] = (np.cumsum(panel.weights[o]) - panel.weights[o]) / panel.weights.sum()
    return below


def test_capital_income_matches_dgfip_total_and_concentration(panel):
    w, cap = panel.weights, panel.revenus_capital
    assert np.all(np.isfinite(cap)) and np.all(cap >= 0.0)
    total = float(np.sum(w * cap))
    assert total / 1e6 == pytest.approx(TARGETS["revenus_capital_meur"], rel=1e-6)
    below = _gross_income_fractile(panel)
    groups = {
        "revenus_capital_part_top_0_1": below >= 0.999,
        "revenus_capital_part_p99_p99_9": (below >= 0.99) & (below < 0.999),
        "revenus_capital_part_p90_p99": (below >= 0.90) & (below < 0.99),
    }
    for key, m in groups.items():
        assert np.sum(w[m] * cap[m]) / total == pytest.approx(TARGETS[key], abs=1e-6)
    # The motivating figures: 266 bn before, 14 % of it to the top 0.1 %; ~1.0-1.3 M EUR a
    # year per top-0.1 % household and ~0.2 kEUR for the bottom 90 % in DGFiP-based estimates.
    top = groups["revenus_capital_part_top_0_1"]
    assert 1.0e6 < np.sum(w[top] * cap[top]) / np.sum(w[top]) < 1.35e6
    bottom = below < 0.90
    assert np.sum(w[bottom] * cap[bottom]) / np.sum(w[bottom]) < 300.0


def _wage_shares_by_own_rank(wages, weights):
    m = wages > 0.0
    o = np.argsort(-wages[m], kind="mergesort")
    w, mass = weights[m][o], (weights[m] * wages[m])[o]
    pop, cum = np.cumsum(w) / w.sum(), np.cumsum(mass) / mass.sum()
    return {top: float(np.interp(top, pop, cum)) for top in (0.001, 0.01, 0.10)}


def test_wage_concentration_matches_insee(panel):
    """Insee, France portrait social 2025, figure 5: in 2022 the top 0.1 % of employees receive
    1.9 % of the wage bill (the target) and the top 1 % receive 6.9 % (not targeted: a check).
    Before: 3.3 % and 9.7 %."""
    w, wages = panel.weights, panel.salaire_brut
    shares = _wage_shares_by_own_rank(wages, w)
    assert shares[0.001] == pytest.approx(TARGETS["salaires_part_top_0_1"], abs=0.0005)
    assert shares[0.01] == pytest.approx(0.069, abs=0.004)
    assert float(np.sum(w * wages)) / 1e6 == pytest.approx(TARGETS["salaires_bruts_meur"], rel=1e-3)
    # Second check, from DGFiP (IRCOM, 2024 incomes): the richest 31,700 tax households declare
    # about 0.37 M EUR of wages and 0.12 of professional profits each; 0.6-0.65 gross in 2026.
    # Known gap since gross wages were corrected (2026-12-26): the panel gives 0.86, about 35 %
    # high. A share of 1.5 % would give 0.68 but too little to the top 1 % (6.2 %): open item 8.
    top = _gross_income_fractile(panel) >= 0.999
    assert np.sum(w[top] * wages[top]) / np.sum(w[top]) == pytest.approx(0.86e6, abs=0.04e6)


def test_wage_compression_worked_example_and_bad_inputs():
    """| wage (threshold 100) | exponent 0.5       |
    |----------------------|--------------------|
    | 50, 100              | unchanged          |
    | 400                  | 100 x 4^0.5 = 200  |
    """
    rng = np.random.default_rng(0)
    wages, w = rng.pareto(2.0, 50_000) + 1.0, np.ones(50_000)
    before = _wage_shares_by_own_rank(wages, w)[0.001]
    out = _compress_top_wages(wages, w, top_0_1_share=0.6 * before)
    assert _wage_shares_by_own_rank(out, w)[0.001] == pytest.approx(0.6 * before, rel=1e-3)
    assert np.sum(w * out) == pytest.approx(np.sum(w * wages))  # same wage bill
    assert np.array_equal(np.argsort(out), np.argsort(wages))  # same order
    low = wages < np.quantile(wages, 0.9)  # below the threshold: all scaled by one factor
    assert np.ptp(out[low] / wages[low]) < 1e-12
    # Zero wages (pensioners, inactive) stay at zero and are not counted as earners.
    padded = _compress_top_wages(
        np.r_[wages, np.zeros(9)], np.ones(50_009), top_0_1_share=0.6 * before
    )
    assert np.allclose(padded[:-9], out) and not np.any(padded[-9:])
    with pytest.raises(ValueError, match="below the share"):  # it only lowers the top share
        _compress_top_wages(wages, w, top_0_1_share=1.5 * before)
    with pytest.raises(ValueError, match="cannot reach"):
        _compress_top_wages(wages, w, top_0_1_share=0.0011)
    with pytest.raises(ValueError, match="finite and non-negative"):
        _compress_top_wages(np.r_[wages[:-1], np.nan], w, top_0_1_share=0.6 * before)
    with pytest.raises(ValueError, match="weights must be finite"):
        _compress_top_wages(wages, np.r_[w[:-1], -1.0], top_0_1_share=0.6 * before)
    with pytest.raises(ValueError, match="needs earners"):  # nobody who earns has a weight
        _compress_top_wages(np.r_[wages, 0.0], np.r_[0.0 * w, 1.0], top_0_1_share=0.6 * before)


def test_capital_income_calibration_rejects_bad_inputs():
    """A realistic fixture that passes, then one broken input per case."""
    rng = np.random.default_rng(0)
    base, other, w = rng.lognormal(7.0, 1.5, 1_000), rng.lognormal(10.0, 0.8, 1_000), np.ones(1_000)
    ok = _calibrate_capital_income(base, other, w, total_eur=1e6, top_shares=(0.5, 0.32, 0.11))
    assert float(np.sum(w * ok)) == pytest.approx(1e6)
    with pytest.raises(ValueError, match="positive total"):
        _calibrate_capital_income(base, other, w, total_eur=0.0, top_shares=(0.5, 0.32, 0.11))
    with pytest.raises(ValueError, match="positive total"):  # nothing left for the bottom 90 %
        _calibrate_capital_income(base, other, w, total_eur=1e6, top_shares=(0.6, 0.3, 0.1))
    bad = base.copy()
    bad[3] = np.nan
    with pytest.raises(ValueError, match="finite and non-negative"):
        _calibrate_capital_income(bad, other, w, total_eur=1e6, top_shares=(0.5, 0.32, 0.11))
    with pytest.raises(ValueError, match="positive weighted sum"):
        _calibrate_capital_income(
            np.zeros_like(base), other, w, total_eur=1e6, top_shares=(0.5, 0.32, 0.11)
        )
    with pytest.raises(ValueError, match="positive total"):  # a NaN that is not the first share
        _calibrate_capital_income(base, other, w, total_eur=1e6, top_shares=(0.5, np.nan, 0.11))


@pytest.mark.parametrize("bad", [np.nan, np.inf, -1.0])
def test_calibrations_reject_bad_weights(bad):
    rng = np.random.default_rng(0)
    values, w = rng.lognormal(12.0, 1.5, 1_000), np.ones(1_000)
    w[7] = bad
    with pytest.raises(ValueError, match="weights must be finite"):
        _calibrate_capital_income(values, values, w, total_eur=1e6, top_shares=(0.5, 0.32, 0.11))
    with pytest.raises(ValueError, match="weights must be finite"):
        _calibrate_rental_income(values, w, total_eur=1e6, top_mean_eur=2e3, top_share=0.01)
    with pytest.raises(ValueError, match="weights must be finite"):
        _ifi_taxable_bases(values, w, TARGETS)
    with pytest.raises(ValueError, match="same shape"):
        _ifi_taxable_bases(values, w[:-1], TARGETS)


def test_ifi_calibration_rejects_undefined_targets_and_values():
    values, w = np.full(1_000, 2e6), np.full(1_000, 1_000.0)
    broken = {**TARGETS, f"ifi_moyen_{_IFI_BRACKETS[1][-1]}_eur": float("nan")}
    with pytest.raises(ValueError, match="positive and finite"):
        _ifi_taxable_bases(values, w, broken)
    values[3] = np.nan
    with pytest.raises(ValueError, match="property values must be finite"):
        _ifi_taxable_bases(values, w, TARGETS)


@pytest.mark.parametrize(
    ("base", "tax"),
    [(1_300_000.0, 0.0), (1_350_000.0, 2_225.0), (3_000_000.0, 15_690.0), (12e6, 128_190.0)],
)
def test_ifi_formula_worked_examples(base, tax):
    assert float(_ifi_due(np.array([base]))[0]) == pytest.approx(tax, abs=0.5)


def test_ifi_matches_dgfip_payers_yield_and_brackets_on_the_engine_sample(panel):
    """On the records policyengine-fr runs (every 4th, reweighted), the IFI bases give DGFiP's
    186,094 payers and 2,159 M EUR, with its share of payers and mean IFI in each bracket.
    Before: ~78,000 payers, 62 % of the IFI paid by the top 0.1 % by income."""
    idx = np.arange(0, panel.n_records, 4)
    w = panel.weights[idx] * (panel.weights.sum() / panel.weights[idx].sum())
    prop = _property_tax_inputs(panel, idx, w)
    base = (0.7 * prop["ifi_rp"] + prop["ifi_other"])[idx]
    tax = _ifi_due(base)
    payers = tax > 0.0
    assert np.sum(w[payers]) == pytest.approx(TARGETS["foyers_ifi"], rel=0.01)
    assert np.sum(w * tax) / 1e6 == pytest.approx(TARGETS["ifi_meur"], rel=0.01)
    shares = np.array([TARGETS[f"ifi_part_foyers_{k}"] for *_, k in _IFI_BRACKETS])
    shares /= shares.sum()
    for (lo, hi, key), share in zip(_IFI_BRACKETS, shares, strict=True):
        m = (base > lo) & (base <= hi)
        assert np.sum(w[m]) / np.sum(w[payers]) == pytest.approx(share, abs=0.005)
        mean = np.sum(w[m] * tax[m]) / np.sum(w[m])
        assert mean == pytest.approx(TARGETS[f"ifi_moyen_{key}_eur"], rel=0.005)
    # Outside the sample every input is zero; inside, payers rank first by property.
    others = np.setdiff1d(np.arange(panel.n_records), idx)
    assert not np.any(prop["ifi_rp"][others]) and not np.any(prop["dmto"][others])


def test_ifi_calibration_rejects_impossible_targets():
    """A realistic fixture that passes, then one broken target per case."""
    rng = np.random.default_rng(0)
    value, w = rng.lognormal(13.5, 1.2, 2_000), np.full(2_000, 1_000.0)  # 2 M households
    bases = _ifi_taxable_bases(value, w, TARGETS)
    assert np.sum(w[_ifi_due(bases) > 0.0]) == pytest.approx(TARGETS["foyers_ifi"], rel=0.01)
    with pytest.raises(ValueError, match="fewer households"):
        _ifi_taxable_bases(value, w, {**TARGETS, "foyers_ifi": 3e6})
    with pytest.raises(ValueError, match="must be positive"):
        _ifi_taxable_bases(value, w, {**TARGETS, "ifi_moyen_5_10m_eur": 0.0})
    with pytest.raises(ValueError, match="unreachable"):  # above the bracket's maximum IFI
        _ifi_taxable_bases(value, w, {**TARGETS, "ifi_moyen_1_3_2_57m_eur": 50_000.0})


def test_property_inputs_need_weights_with_rows(panel):
    with pytest.raises(ValueError, match="rows and their weights"):
        _property_tax_inputs(panel, np.arange(0, panel.n_records, 4))


def test_wealth_split_declines_for_real_estate_and_lowers_top_land(panel):
    """Real-estate share declines smoothly across wealth fractiles (Insee HVP / DINA), land is
    keyed on real estate, and capital_base on financial wealth (review 2026-12-23: before, flat
    0.46 * wealth_eur gave Top 0.1 % by gross income ~7.7 M EUR of land)."""
    from france_2040.parameters import PARAMETER_BY_ID

    w = panel.weights
    re_w = panel.patrimoine_immobilier
    fin_w = panel.patrimoine_financier
    net_w = panel.patrimoine_net
    assert np.all(np.isfinite(re_w)) and np.all(re_w >= 0.0)
    assert np.all(np.isfinite(fin_w)) and np.all(fin_w >= 0.0)
    assert np.allclose(re_w + fin_w, net_w)
    is_owner = np.isin(panel.tenure, (0, 1))
    assert np.all(re_w[~is_owner] == 0.0)

    ow = np.argsort(net_w, kind="mergesort")
    below_w = np.empty(net_w.size)
    below_w[ow] = (np.cumsum(w[ow]) - w[ow]) / w.sum()

    def re_share(mask: np.ndarray) -> float:
        return float(np.sum(w[mask] * re_w[mask]) / np.sum(w[mask] * net_w[mask]))

    re_mid = re_share((below_w >= 0.30) & (below_w < 0.90) & is_owner)
    re_d10 = re_share(below_w >= 0.90)
    re_t1 = re_share(below_w >= 0.99)
    re_t01 = re_share(below_w >= 0.999)
    assert 0.60 < re_mid < 0.78
    assert 0.42 < re_d10 < 0.56
    assert 0.28 < re_t1 < 0.40
    assert 0.18 < re_t01 < 0.28
    assert re_mid > re_d10 > re_t1 > re_t01

    below_inc = _gross_income_fractile(panel)
    top01 = below_inc >= 0.999
    top01_land = float(np.sum(w[top01] * panel.valeur_terrain[top01]) / np.sum(w[top01]))
    assert top01_land < 4.5e6
    assert PARAMETER_BY_ID["part_immobilier_haut_patrimoine"].value == pytest.approx(0.20)


def test_wealth_split_rejects_bad_inputs():
    wealth = np.array([1e5, 1e6, 1e7])
    owners = np.array([True, True, True])
    with pytest.raises(ValueError, match="invalid real-estate wealth share"):
        _split_real_estate_and_financial_wealth(wealth, owners, share_middle=0.2, share_top=0.5)
    with pytest.raises(ValueError, match="invalid real-estate wealth share"):
        _split_real_estate_and_financial_wealth(wealth, owners, half_wealth_eur=0.0)
    with pytest.raises(ValueError, match="finite and non-negative"):
        _split_real_estate_and_financial_wealth(np.array([-1.0, 1e5, 1e6]), owners)
    with pytest.raises(ValueError, match="finite and non-negative"):
        _split_real_estate_and_financial_wealth(np.array([np.nan, 1e5, 1e6]), owners)
