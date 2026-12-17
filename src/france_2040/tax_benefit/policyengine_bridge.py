"""Direct Python bridge to policyengine-fr (single canonical source of French tax-benefit law)."""

from __future__ import annotations

import warnings
from dataclasses import dataclass

import numpy as np

from france_2040.config import MIN_CELL_RECORDS
from france_2040.panel.generator import SyntheticPanel


@dataclass(frozen=True)
class PolicyEngineBridgeResult:
    """Statutory household-level revenue & decile incidence extracted from policyengine-fr."""

    available: bool
    year: int
    r_stat_meur: float
    deciles: list[dict[str, float | int | str | bool]]
    pareto_tail: list[dict[str, float | int | str | bool]]
    modelled_tail_note: str


def is_policyengine_available() -> bool:
    try:
        import policyengine_fr  # noqa: F401

        return True
    except ImportError:
        return False


def _weighted_quantile_cuts(
    values: np.ndarray, weights: np.ndarray, probs: list[float]
) -> list[float]:
    order = np.argsort(values, kind="mergesort")
    v_s = values[order]
    w_s = weights[order]
    cum_w = np.cumsum(w_s)
    total = float(cum_w[-1]) if cum_w.size else 1.0
    out = []
    for p in probs:
        idx = int(np.searchsorted(cum_w, p * total, side="left"))
        idx = min(max(idx, 0), v_s.size - 1)
        out.append(float(v_s[idx]))
    return out


def _compose_reforms(lever_values: dict[str, float]):
    import policyengine_fr.reforms as pe_reforms
    from policyengine_core.reforms import Reform

    active: list[type[Reform]] = []
    if lever_values.get("af_deplafonnement", 0.0) >= 0.5 and hasattr(
        pe_reforms, "make_af_deplafonnement_reform"
    ):
        active.append(pe_reforms.make_af_deplafonnement_reform())
    af1 = lever_values.get("af_premier_enfant_ou_taux", 0.0)
    if af1 > 1e-6 and hasattr(pe_reforms, "make_af_premier_enfant_reform"):
        active.append(pe_reforms.make_af_premier_enfant_reform(taux_premier_enfant=float(af1)))
    qf = lever_values.get("ir_plafond_qf", 1.0)
    if abs(qf - 1.0) > 1e-6 and hasattr(pe_reforms, "make_ir_plafond_qf_reform"):
        active.append(pe_reforms.make_ir_plafond_qf_reform(multiplier=float(qf)))
    lvt_code = round(lever_values.get("lvt_scenario", 0.0))
    lvt_map = {1: "S1", 2: "S2", 3: "S2_IFI", 4: "S3", 5: "S3_IFI"}
    if lvt_code in lvt_map:
        active.append(pe_reforms.make_lvt_shift_reform(lvt_map[lvt_code]))
    ir_pct = lever_values.get("ir_bareme_delta", 0.0)
    if abs(ir_pct) > 1e-6:
        active.append(pe_reforms.make_ir_proportional_reform(1.0 + ir_pct / 100.0))
    pfu_pp = lever_values.get("pfu_delta", 0.0)
    if abs(pfu_pp) > 1e-6:
        active.append(pe_reforms.make_pfu_delta_reform(pfu_pp / 100.0))
    tva_pp = lever_values.get("tva_normal", 0.0)
    if abs(tva_pp) > 1e-6:
        active.append(pe_reforms.make_tva_delta_reform(delta_normal=tva_pp / 100.0))
    cp_pp = lever_values.get("cotis_patronales_delta", 0.0)
    if abs(cp_pp) > 1e-6 and hasattr(pe_reforms, "make_cotisations_patronales_delta_reform"):
        active.append(pe_reforms.make_cotisations_patronales_delta_reform(cp_pp))
    csg_pp = lever_values.get("csg_activite_delta", 0.0)
    if abs(csg_pp) > 1e-6:
        active.append(pe_reforms.make_csg_all_bases_delta_reform(csg_pp / 100.0))
    are_pct = lever_values.get("travail_assurance_chomage", 0.0)
    if abs(are_pct) > 1e-6:
        active.append(pe_reforms.make_are_delta_reform(are_pct / 100.0))
    rgdu_int = lever_values.get("smic_rgdu_slope", 0.0)
    if rgdu_int > 1e-6 and hasattr(pe_reforms, "make_rgdu_slope_reform"):
        active.append(pe_reforms.make_rgdu_slope_reform(exposant=1.75 - 0.75 * rgdu_int))
    pen_pct = lever_values.get("indexation_pensions", 0.0)
    if abs(pen_pct) > 1e-6:
        active.append(pe_reforms.make_pension_indexation_reform(pen_pct / 100.0))

    if not active:
        return None

    class CompositeFrance2040Reform(Reform):
        name = "France 2040 composite statutory reform"

        def apply(self):
            for ref in active:
                ref.apply(self)

    return CompositeFrance2040Reform


def compute_panel_incidence_with_policyengine(
    panel: SyntheticPanel,
    lever_values: dict[str, float],
    year: int = 2026,
    *,
    sample_stride: int = 4,
) -> PolicyEngineBridgeResult:
    """Run statutory baseline vs composite reform on the calibrated panel via policyengine-fr.

    Uses ``sample_stride`` (default 4 -> 10,000 representative records across all strata)
    for fast interactive batch execution, or ``sample_stride=1`` for all 40,000 records.
    """
    if not is_policyengine_available():
        return PolicyEngineBridgeResult(
            available=False,
            year=year,
            r_stat_meur=0.0,
            deciles=[],
            pareto_tail=[],
            modelled_tail_note="policyengine-fr not installed in current Python environment",
        )

    from policyengine_core.simulations import SimulationBuilder
    from policyengine_fr import CountryTaxBenefitSystem

    idx = np.arange(0, panel.n_records, sample_stride, dtype=np.int64)
    n_sub = int(idx.size)
    w_sub = panel.weights[idx] * (float(np.sum(panel.weights)) / float(np.sum(panel.weights[idx])))
    is_tail_sub = panel.is_modelled_tail[idx]

    y_str = str(year)
    ind_ids = [f"p{i}" for i in range(n_sub)]
    ff_ids = [f"f{i}" for i in range(n_sub)]
    fam_ids = [f"fa{i}" for i in range(n_sub)]
    men_ids = [f"m{i}" for i in range(n_sub)]

    individus = {
        pid: {
            "age": {y_str: round(panel.age_ref[k])},
            "salaire_brut": {y_str: float(panel.salaire_brut[k])},
            "pension_retraite": {y_str: float(panel.pension_retraite[k])},
            "revenus_capital": {y_str: float(panel.revenus_capital[k])},
        }
        for pid, k in zip(ind_ids, idx)
    }
    foyers = {
        fid: {
            "declarants": [pid],
            "revenus_fonciers_bruts": {y_str: float(panel.revenus_fonciers[k])},
        }
        for fid, pid, k in zip(ff_ids, ind_ids, idx)
    }
    familles = {faid: {"parents": [pid], "enfants": []} for faid, pid in zip(fam_ids, ind_ids)}
    menages = {
        mid: {
            "personnes_de_reference": [pid],
            "valeur_terrain_imposable": {y_str: float(panel.valeur_terrain[k])},
            "taxe_fonciere_locale": {y_str: float(0.00716 * panel.valeur_terrain[k])},
        }
        for mid, pid, k in zip(men_ids, ind_ids, idx)
    }

    data = {
        "individus": individus,
        "foyers_fiscaux": foyers,
        "familles": familles,
        "menages": menages,
    }

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tbs_base = CountryTaxBenefitSystem(strict_years=False)
        sim_base = SimulationBuilder().build_from_entities(tbs_base, data)
        ndv_base = np.asarray(sim_base.calculate("revenu_disponible", y_str), dtype=np.float64)

        reform_cls = _compose_reforms(lever_values)
        if reform_cls is None:
            ndv_ref = ndv_base
        else:
            tbs_ref = reform_cls(CountryTaxBenefitSystem(strict_years=False))
            sim_ref = SimulationBuilder().build_from_entities(tbs_ref, data)
            ndv_ref = np.asarray(sim_ref.calculate("revenu_disponible", y_str), dtype=np.float64)

    delta_ndv = ndv_ref - ndv_base
    r_stat_meur = -float(np.sum(w_sub * delta_ndv)) / 1e6

    cuts = _weighted_quantile_cuts(ndv_base, w_sub, [0.1 * d for d in range(1, 10)])
    bounds = [-np.inf, *cuts, np.inf]
    deciles: list[dict[str, float | int | str | bool]] = []
    for d in range(10):
        mask = (ndv_base >= bounds[d]) & (
            ndv_base < bounds[d + 1] if d < 9 else ndv_base <= bounds[d + 1]
        )
        cnt = int(np.sum(mask))
        w_m = float(np.sum(w_sub[mask]))
        mean_delta = float(np.sum(w_sub[mask] * delta_ndv[mask]) / w_m) if w_m > 0 else 0.0
        mean_base = float(np.sum(w_sub[mask] * ndv_base[mask]) / w_m) if w_m > 0 else 1.0
        deciles.append(
            {
                "id": f"D{d + 1}",
                "unweighted_n": cnt,
                "passes_30_guard": cnt >= MIN_CELL_RECORDS,
                "eur_yr": round(mean_delta, 1),
                "pct_ndv": round(100.0 * mean_delta / max(mean_base, 1.0), 3),
                "contains_modelled_tail": bool(np.any(is_tail_sub[mask])),
            }
        )

    tail_cuts = _weighted_quantile_cuts(ndv_base, w_sub, [0.99, 0.999])
    pareto_specs = [("Top 1%", tail_cuts[0]), ("Top 0.1%", tail_cuts[1])]
    pareto_tail: list[dict[str, float | int | str | bool]] = []
    for label, thr in pareto_specs:
        mask = ndv_base >= thr
        cnt = int(np.sum(mask))
        w_m = float(np.sum(w_sub[mask]))
        mean_delta = float(np.sum(w_sub[mask] * delta_ndv[mask]) / w_m) if w_m > 0 else 0.0
        pareto_tail.append(
            {
                "id": label,
                "unweighted_n": cnt,
                "passes_30_guard": cnt >= MIN_CELL_RECORDS,
                "eur_yr": round(mean_delta, 1),
                "contains_modelled_tail": True,
            }
        )

    return PolicyEngineBridgeResult(
        available=True,
        year=year,
        r_stat_meur=r_stat_meur,
        deciles=deciles,
        pareto_tail=pareto_tail,
        modelled_tail_note="Strates I5/I6/W3 = points de queue Pareto modélisés (gpinter) ; aucune fiche individuelle affichée.",
    )
