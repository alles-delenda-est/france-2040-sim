"""Direct Python bridge to policyengine-fr (single canonical source of French tax-benefit law)."""

from __future__ import annotations

import warnings
from dataclasses import dataclass, field

import numpy as np

from france_2040.adapters import PublishedTablesAdapter
from france_2040.config import MIN_CELL_RECORDS
from france_2040.macro.rgdu_cost import rgdu_design
from france_2040.macro.tax_financing import params_for
from france_2040.panel.generator import SyntheticPanel, check_weights
from france_2040.parameters import (
    EMPLOYER_SSC_WAGE_PASS_THROUGH,
    EMPLOYER_SSC_WAGE_PASS_THROUGH_OPTIONS,
    IFI_LAND_SHARE_MAIN_RESIDENCE,
    IFI_LAND_SHARE_OTHER_PROPERTY,
    IFI_RENTAL_GROSS_YIELD,
    NET_WAGE_SHARE_OF_GROSS,
    REFERENCE_LEGAL_AGE,
)
from france_2040.tax_benefit.household_vat import indexation_rate, vat_paid_total_md
from france_2040.tax_benefit.pension_cuts import PensionLosses, pension_losses


@dataclass(frozen=True)
class PolicyEngineBridgeResult:
    """Statutory household-level revenue & decile incidence extracted from policyengine-fr."""

    available: bool
    year: int
    r_stat_meur: float
    deciles: list[dict[str, float | int | str | bool]]
    pareto_tail: list[dict[str, float | int | str | bool]]
    modelled_tail_note: str
    active_reforms: list[str] = field(default_factory=list)
    # Components added on top of the policyengine-fr direct-tax/benefit pass (M EUR totals on
    # the panel; positive = revenue raised from households).
    vat_points: float = 0.0
    r_tva_meur: float = 0.0
    vat_scale_to_budget: float = 1.0
    # Higher pensions and benefits that follow the VAT rise (+ = received by households), and
    # their common rate of increase
    tva_indexation_meur: float = 0.0
    tva_indexation_rate: float = 0.0
    lvt_incremental_rate: float = 0.0
    r_lvt_incremental_meur: float = 0.0
    # Pension cuts (M EUR, + = lost by households, after the tax and benefits that change with
    # them) and their gross totals. The shares give the tax returned, found by policyengine-fr.
    r_equinoxe_meur: float = 0.0
    equinoxe_gross_meur: float = 0.0
    equinoxe_scale_to_budget: float = 0.0
    equinoxe_tax_return_share: float | None = None
    legal_age: float = REFERENCE_LEGAL_AGE
    r_legal_age_meur: float = 0.0
    legal_age_gross_meur: float = 0.0
    legal_age_tax_return_share: float | None = None
    wage_pass_through: float = 0.0
    r_wage_pass_through_meur: float = 0.0
    # The wage view is proportional to the pass-through: totals and cells also carry the
    # figure at 100 %, so the Atlas can show any of the options without another engine run.
    wage_pass_through_options: list[float] = field(default_factory=list)
    r_wage_full_meur: float = 0.0
    employer_saving_engine_md: dict[str, float] = field(default_factory=dict)
    employer_scale_to_budget: dict[str, float] = field(default_factory=dict)
    ranking: str = "niveau_de_vie"
    coverage_note: str = ""
    # Property taxes the LVT swaps replace, as policyengine-fr computes them on the panel
    # (M EUR): under current law, and under the composite reform.
    property_taxes_base_meur: dict[str, float] = field(default_factory=dict)
    property_taxes_reform_meur: dict[str, float] = field(default_factory=dict)


# OECD-modified equivalence scale (Insee): 1 for the first adult, 0.5 per other person aged 14+,
# 0.3 per child under 14.
_UC_FIRST_ADULT = 1.0
_UC_OTHER_14PLUS = 0.5
_UC_CHILD_UNDER_14 = 0.3
# Panel employment_status codes (see panel/generator.py).
_STATUS_PRIVATE_EMPLOYEE = 0
_STATUS_UNEMPLOYED = 3
# Panel tenure codes for owners (0 = outright, 1 = mortgage; see panel/generator.py).
_OWNER_TENURES = (0, 1)
# THRS only on other property above this value (policyengine-fr population/archetypes.py).
_THRS_MIN_OTHER_PROPERTY_EUR = 50_000.0


def _property_market_values(panel: SyntheticPanel) -> tuple[np.ndarray, np.ndarray]:
    """Market value of each household's main residence and other property, in EUR.

    Derived from land value and rental income with policyengine-fr's population ratios
    (land = 0.55 x main residence + 0.58 x other property; rents = 3.6 % x other property).
    Owners only: the panel holds land and rental income only for owners, so the property taxes
    an LVT swap abolishes fall on the same households as the land tax that replaces them.
    """
    is_owner = np.isin(panel.tenure, _OWNER_TENURES)
    other = np.where(
        is_owner, np.maximum(panel.revenus_fonciers, 0.0) / IFI_RENTAL_GROSS_YIELD, 0.0
    )
    land_rp = np.maximum(panel.valeur_terrain - IFI_LAND_SHARE_OTHER_PROPERTY * other, 0.0)
    rp = np.where(is_owner, land_rp / IFI_LAND_SHARE_MAIN_RESIDENCE, 0.0)
    return rp, other


# IFI 2024 brackets of net taxable base (EUR) and their keys in the published targets.
_IFI_BRACKETS: tuple[tuple[float, float, str], ...] = (
    (1_300_000.0, 2_570_000.0, "1_3_2_57m"),
    (2_570_000.0, 5_000_000.0, "2_57_5m"),
    (5_000_000.0, 10_000_000.0, "5_10m"),
    (10_000_000.0, float("inf"), "10m_plus"),
)
_IFI_THRESHOLD_EUR = 1_300_000.0
# Payers' bases start this far above a bracket floor: policyengine-fr stores inputs in float32
# and recomputes the base, which could round a base a few cents above 1.3 M EUR down to it.
_IFI_FLOOR_MARGIN_EUR = 100.0
_IFI_MAIN_RESIDENCE_ABATEMENT = 0.30


def _ifi_due(base: np.ndarray) -> np.ndarray:
    """IFI on a net taxable base, as policyengine-fr computes it (CGI art. 977: barème from
    0.8 M EUR once the base exceeds 1.3 M EUR, decote up to 1.4 M EUR; no 75 % income cap).
    Used only to calibrate the bases; the bridge test checks it against the engine."""
    b = np.asarray(base, dtype=np.float64)
    tax = (
        0.005 * np.clip(b - 800_000.0, 0.0, 500_000.0)
        + 0.007 * np.clip(b - 1_300_000.0, 0.0, 1_270_000.0)
        + 0.010 * np.clip(b - 2_570_000.0, 0.0, 2_430_000.0)
        + 0.0125 * np.clip(b - 5_000_000.0, 0.0, 5_000_000.0)
        + 0.015 * np.maximum(b - 10_000_000.0, 0.0)
    )
    decote = np.where(
        (b > _IFI_THRESHOLD_EUR) & (b < 1_400_000.0), np.maximum(17_500.0 - 0.0125 * b, 0.0), 0.0
    )
    return np.where(b > _IFI_THRESHOLD_EUR, np.maximum(tax - decote, 0.0), 0.0)


def _ifi_taxable_bases(
    property_rank_value: np.ndarray, weights: np.ndarray, targets: dict[str, float]
) -> np.ndarray:
    """Net taxable IFI base per household, calibrated to DGFiP's IFI 2024 by bracket.

    The ``foyers_ifi`` households with the most property pay; they are split into the four
    DGFiP brackets of net taxable base by their published shares, in property order. Within a
    bracket the base rises with property rank (a power curve between the bracket bounds; a
    Pareto tail above 10 M EUR) whose parameter is set so the bracket's mean IFI equals the
    mean DGFiP reports as paid. Calibrating to tax paid, not to the declared base, absorbs the
    75 % income cap and gift reductions policyengine-fr does not model. Other households keep
    their property value, scaled together below the threshold if needed (they pay no IFI).
    """
    n_payers = float(targets["foyers_ifi"])
    shares = np.array([targets[f"ifi_part_foyers_{k}"] for *_, k in _IFI_BRACKETS])
    mean_tax = [float(targets[f"ifi_moyen_{k}_eur"]) for *_, k in _IFI_BRACKETS]
    # Written so that a NaN is refused too
    if not all(0.0 < x < np.inf for x in (n_payers, *shares, *mean_tax)):
        raise ValueError("IFI targets must be positive and finite")
    check_weights(weights, property_rank_value)
    if not np.all(np.isfinite(property_rank_value)):
        raise ValueError("property values must be finite")
    shares = shares / shares.sum()
    value = np.maximum(np.asarray(property_rank_value, dtype=np.float64), 0.0)
    if float(np.sum(weights[value > 0.0])) < n_payers:
        raise ValueError("fewer households with property than IFI payers")

    order = np.argsort(-value, kind="mergesort")
    rank_mid = np.empty(value.size, dtype=np.float64)  # weighted households above, mid-point
    rank_mid[order] = np.cumsum(weights[order]) - 0.5 * weights[order]
    q = rank_mid / n_payers  # 0 = most property; payers have q < 1
    base = np.zeros(value.size, dtype=np.float64)
    hi_edge = 0.0
    for j in range(len(_IFI_BRACKETS) - 1, -1, -1):  # from the top bracket down
        lo_b, hi_b, key = _IFI_BRACKETS[j]
        lo_edge, hi_edge = hi_edge, 1.0 if j == 0 else hi_edge + shares[j]
        m = (q >= lo_edge) & (q < hi_edge)
        if not np.any(m):
            raise ValueError(f"no panel household in IFI bracket {key}")
        u = np.clip(1.0 - (q[m] - lo_edge) / (hi_edge - lo_edge), 0.0, 1.0 - 1e-9)
        wm = weights[m]

        if np.isinf(hi_b):

            def curve(t: float, u: np.ndarray = u, lo: float = lo_b) -> np.ndarray:
                return (lo + _IFI_FLOOR_MARGIN_EUR) * (1.0 - u) ** (-1.0 / t)  # Pareto

            t_lo, t_hi = 1.05, 60.0
        else:

            def curve(
                t: float, u: np.ndarray = u, lo: float = lo_b, hi: float = hi_b
            ) -> np.ndarray:
                lo_m = lo + _IFI_FLOOR_MARGIN_EUR
                return lo_m + (hi - lo_m) * u ** np.exp(t)  # power curve, exponent e^t

            t_lo, t_hi = -8.0, 8.0

        def mean_due(t: float, wm: np.ndarray = wm, curve=curve) -> float:
            return float(np.sum(wm * _ifi_due(curve(t))) / np.sum(wm))

        # Mean IFI falls as the parameter rises (bases pushed towards the bracket floor).
        if not mean_due(t_hi) <= mean_tax[j] <= mean_due(t_lo):
            raise ValueError(f"IFI bracket {key}: mean {mean_tax[j]:.0f} EUR unreachable")
        for _ in range(100):
            t_mid = 0.5 * (t_lo + t_hi)
            if mean_due(t_mid) > mean_tax[j]:
                t_lo = t_mid
            else:
                t_hi = t_mid
        base[m] = curve(0.5 * (t_lo + t_hi))

    payers = q < 1.0
    others = ~payers
    top_other = float(np.max(value[others])) if np.any(others) else 0.0
    scale = min(1.0, 0.999 * _IFI_THRESHOLD_EUR / top_other) if top_other > 0.0 else 1.0
    base[others] = value[others] * scale
    return base


def _property_tax_inputs(
    panel: SyntheticPanel, rows: np.ndarray | None = None, weights: np.ndarray | None = None
) -> dict[str, np.ndarray]:
    """Per-household property inputs for policyengine-fr, so the taxes an LVT swap replaces
    are all present: IFI (net taxable values), transfer duties (DMTO, annualised) and the
    second-home tax (THRS). They are calibrated on ``rows`` with ``weights`` (the records the
    engine runs, default the whole panel); other entries are 0.

    IFI: see ``_ifi_taxable_bases`` (DGFiP 2024 payers and tax by bracket). DMTO and THRS are
    allocated to their published household totals: DMTO by market value, as an expected annual
    burden (~0.18 % of value, i.e. ~5.8 % duty x 3.1 % turnover), not the cash paid by movers;
    THRS on other property above 50 kEUR, as in policyengine-fr's archetypes.
    """
    if (rows is None) != (weights is None):
        raise ValueError("pass rows and their weights together (sample weights must be rescaled)")
    rows = np.arange(panel.n_records) if rows is None else np.asarray(rows)
    w = panel.weights if weights is None else np.asarray(weights, dtype=np.float64)
    if w.shape != rows.shape:
        raise ValueError("weights must have one entry per row")
    rp_all, other_all = _property_market_values(panel)
    rp, other = rp_all[rows], other_all[rows]
    targets = PublishedTablesAdapter().load_tables().macro_targets_2026
    for key in ("dmto_meur", "thrs_meur"):
        if not targets.get(key, 0.0) > 0.0:
            raise ValueError(f"published target {key!r} missing or not positive")
    market = rp + other
    second_homes = np.where(other > _THRS_MIN_OTHER_PROPERTY_EUR, other, 0.0)
    bases = (float(np.sum(w * market)), float(np.sum(w * second_homes)))
    if min(bases) <= 0.0:
        raise ValueError("panel has no property to carry DMTO or THRS")
    # IFI base at market value (main residence after its 30 % abatement), then calibrated;
    # both inputs are scaled by the same factor so policyengine-fr rebuilds the same base.
    ifi_market = (1.0 - _IFI_MAIN_RESIDENCE_ABATEMENT) * rp + other
    taxable = _ifi_taxable_bases(ifi_market, w, targets)
    factor = np.divide(taxable, ifi_market, out=np.zeros_like(taxable), where=ifi_market > 0.0)

    def full(x: np.ndarray) -> np.ndarray:
        out = np.zeros(panel.n_records, dtype=np.float64)
        out[rows] = x
        return out

    return {
        "ifi_rp": full(factor * rp),
        "ifi_other": full(factor * other),
        "dmto": full(targets["dmto_meur"] * 1e6 * market / bases[0]),
        "thrs": full(targets["thrs_meur"] * 1e6 * second_homes / bases[1]),
    }


# Property/wealth taxes deducted by policyengine-fr's revenu_disponible so LVT reforms capture
# their abolition, but NOT deducted in Insee's official revenu disponible / niveau de vie concept.
_INSEE_EXCLUDED_PROPERTY_TAXES = (
    "taxe_fonciere",
    "droits_mutation_annualises",
    "taxe_habitation_residence_secondaire",
    "ifi",
)

# Property taxes reported per run: policyengine-fr variable -> label. IFI is per foyer fiscal
# (one per panel household here), the others per menage.
_PROPERTY_TAX_VARIABLES = {
    "ifi": "ifi",
    "droits_mutation_annualises": "dmto",
    "taxe_habitation_residence_secondaire": "thrs",
}


def _property_taxes_meur(sim, y_str: str, w_sub: np.ndarray) -> dict[str, float]:
    """Weighted panel totals of the property taxes an LVT swap replaces, in M EUR."""
    return {
        label: round(float(np.sum(w_sub * np.asarray(sim.calculate(var, y_str)))) / 1e6, 1)
        for var, label in _PROPERTY_TAX_VARIABLES.items()
    }


# Levers that cut employer contributions (the long-run view passes part of them to wages).
# The RGDU redesign (smic_rgdu_slope) is left out: it mostly moves relief between pay levels
# (SMIC pay cannot fall when its relief is cut), and policyengine-fr, lacking hours worked,
# gives part-timers the full rate, so it cannot place the change by household.
_EMPLOYER_LEVERS = ("cotis_patronales_delta",)

# Benefits of policyengine-fr's disposable income that follow prices (family entity, monthly).
# Housing benefit (apl) is 0 today: the panel gives no rents. AAH is not in policyengine-fr's total.
_INDEXED_BENEFITS = (
    "allocations_familiales",
    "allocation_soutien_familial",
    "rsa",
    "prime_activite",
    "aspa",
    "apl",
)

COVERAGE_NOTE = (
    "Effet statique annuel par ménage, réformes pleinement en place (législation 2025). Inclus : impôts directs, cotisations et "
    "prestations calculés par policyengine-fr (dont l'ARE), la TVA (hausse de taux et TVA de "
    "financement : 75,8 % du rendement budgétaire, part payée par les ménages selon la DG "
    "Trésor, répartie par la table d'incidence par décile de niveau de vie), la revalorisation "
    "des pensions et prestations qui suit la hausse des prix (20 % du rendement, à partir de la "
    "2e année), la taxe sur la valeur "
    "du sol incrémentale qui finance des baisses de cotisations (incidence statutaire : "
    "propriétaires du sol), les réductions de pensions Équinoxe 2025 et le recul de l'âge légal "
    "(totaux du budget, répartis selon les pensions du panel et, pour Équinoxe 2025, d'abord entre "
    "tranches de pension selon la DREES ; nets des impôts et prestations qui changent avec elles ; pour l'âge légal, nets aussi des 20 % reportés sur d'autres "
    "prestations). Pour l'âge légal, les salaires gagnés en travaillant plus longtemps ne sont pas "
    "comptés : la perte affichée est donc un maximum. Non inclus : "
    "économies de dépenses publiques, gains de croissance (réformes et IA), impôt sur les "
    "sociétés et impôts de production, cotisations et allègements employeurs (incidence sur "
    "l'employeur) dans la vue statutaire, report sur les loyers, effets de comportement et "
    "d'emploi, et taxe de transition retraites (panneau séparé). La vue « long terme » ajoute "
    "la part estimée des baisses de cotisations employeurs (hors refonte RGDU, qui déplace "
    "surtout les allègements entre niveaux de salaire) transmise aux salaires nets (hypothèse, voir le catalogue des paramètres). Déciles de niveau de vie (revenu disponible par unité de "
    "consommation, seuils calculés sur les personnes ; classement et dénominateurs des % sur le "
    "revenu disponible au sens de l'Insee, avant impôts fonciers et IFI, dont les variations "
    "restent incluses dans l'impact de la réforme). Revenus du capital : base du PFU "
    "déclarée (~68 Md€, concentration DGFiP), hors revenus exonérés (assurance-vie, PEA, "
    "livrets). IFI calé sur la DGFiP 2024 (186 000 redevables, 2,2 Md€, impôt moyen par "
    "tranche). Plus hauts salaires calés sur l'Insee. Limite connue : le panel compte trop peu de "
    "retraités, donc des pensions trop élevées en moyenne."
)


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


def _make_pension_allowance_removal_reform(removal_fraction: float):
    """Build a statutory Reform scaling the CGI art. 158-5-a 10% pension allowance."""
    from policyengine_core.periods import period as make_period
    from policyengine_core.reforms import Reform

    frac = min(1.0, max(0.0, float(removal_fraction)))
    scale = 1.0 - frac

    def _modify(parameters):
        ab = parameters.gov.dgfip.ir.abattement_pensions
        years = range(2024, 2036)
        base_taux = {yr: float(ab.taux(f"{yr}-01-01")) for yr in years}
        base_plafond = {yr: float(ab.plafond(f"{yr}-01-01")) for yr in years}
        base_plancher = {yr: float(ab.plancher(f"{yr}-01-01")) for yr in years}
        for yr in years:
            p_yr = make_period(f"year:{yr}")
            ab.taux.update(period=p_yr, value=base_taux[yr] * scale)
            ab.plafond.update(period=p_yr, value=base_plafond[yr] * scale)
            ab.plancher.update(period=p_yr, value=base_plancher[yr] * scale)
        return parameters

    class PensionAllowanceRemovalReform(Reform):
        name = f"Pension 10% allowance removal ({frac * 100:.0f}%)"

        def apply(self):
            self.modify_parameters(_modify)

    return PensionAllowanceRemovalReform


def _make_pension_allowance_cap_reform(cap_eur: float):
    """Cap of the 10 % pension allowance, per tax household (path without reform: 3,000 EUR)."""
    from policyengine_core.periods import period as make_period
    from policyengine_core.reforms import Reform

    def _modify(parameters):
        cap = parameters.gov.dgfip.ir.abattement_pensions.plafond
        for year in range(2024, 2036):
            cap.update(period=make_period(f"year:{year}"), value=cap_eur)
        return parameters

    class PensionAllowanceCapReform(Reform):
        name = f"Pension 10% allowance capped at {cap_eur:.0f}"

        def apply(self):
            self.modify_parameters(_modify)

    return PensionAllowanceCapReform


def _make_wage_rules_reform(pass_growth: float, smic_growth: float):
    """Social security ceiling and minimum wage relative to prices, when all other amounts follow prices."""
    from policyengine_core.periods import period as make_period
    from policyengine_core.reforms import Reform

    def _modify(parameters):
        urssaf, smic = parameters.gov.urssaf, parameters.gov.smic
        for node, growth in (
            (urssaf.plafond_securite_sociale, pass_growth),
            (smic.horaire_brut, smic_growth),
            (urssaf.cotisations_patronales.smic_horaire_reference_taux_reduits, smic_growth),
        ):
            before = {y: float(node(f"{y}-01-01")) for y in range(2024, 2036)}
            for year, value in before.items():
                node.update(period=make_period(f"year:{year}"), value=value * growth)
        return parameters

    class WageRulesReform(Reform):
        name = f"Ceiling x {pass_growth:.3f}, minimum wage x {smic_growth:.3f}"

        def apply(self):
            self.modify_parameters(_modify)

    return WageRulesReform


def _compose_reforms(lever_values: dict[str, float]):
    import policyengine_fr.reforms as pe_reforms
    from policyengine_core.reforms import Reform

    active: list[type[Reform]] = []
    covered_levers: list[str] = []

    # Part of the path without reform, not a lever: first, so that a removal applies after it
    if "pension_allowance_cap_eur" in lever_values:
        active.append(_make_pension_allowance_cap_reform(lever_values["pension_allowance_cap_eur"]))
    if "pass_growth" in lever_values:
        active.append(
            _make_wage_rules_reform(lever_values["pass_growth"], lever_values["smic_growth"])
        )
    if lever_values.get("af_deplafonnement", 0.0) >= 0.5:
        active.append(pe_reforms.make_af_deplafonnement_reform())
        covered_levers.append("af_deplafonnement")
    af1 = lever_values.get("af_premier_enfant_ou_taux", 0.0)
    if af1 > 1e-6:
        active.append(pe_reforms.make_af_premier_enfant_reform(taux_premier_enfant=float(af1)))
        covered_levers.append("af_premier_enfant_ou_taux")
    qf = lever_values.get("ir_plafond_qf", 1.0)
    if abs(qf - 1.0) > 1e-6:
        active.append(pe_reforms.make_ir_plafond_qf_reform(multiplier=float(qf)))
        covered_levers.append("ir_plafond_qf")
    lvt_code = round(lever_values.get("lvt_scenario", 0.0))
    lvt_map = {1: "S1", 2: "S2", 3: "S2_IFI", 4: "S3", 5: "S3_IFI"}
    if lvt_code in lvt_map:
        active.append(pe_reforms.make_lvt_shift_reform(lvt_map[lvt_code]))
        covered_levers.append("lvt_scenario")
    ir_pct = lever_values.get("ir_bareme_delta", 0.0)
    if abs(ir_pct) > 1e-6:
        active.append(pe_reforms.make_ir_proportional_reform(1.0 + ir_pct / 100.0))
        covered_levers.append("ir_bareme_delta")
    pfu_pp = lever_values.get("pfu_delta", 0.0)
    if abs(pfu_pp) > 1e-6:
        active.append(pe_reforms.make_pfu_delta_reform(pfu_pp / 100.0))
        covered_levers.append("pfu_delta")
    tva_pp = lever_values.get("tva_normal", 0.0)
    if abs(tva_pp) > 1e-6:
        active.append(pe_reforms.make_tva_delta_reform(delta_normal=tva_pp / 100.0))
        covered_levers.append("tva_normal")
    cp_pp = lever_values.get("cotis_patronales_delta", 0.0)
    if abs(cp_pp) > 1e-6:
        active.append(pe_reforms.make_cotisations_patronales_delta_reform(cp_pp, target="maladie"))
        covered_levers.append("cotis_patronales_delta")
    csg_pp = lever_values.get("csg_activite_delta", 0.0)
    if abs(csg_pp) > 1e-6:
        active.append(pe_reforms.make_csg_all_bases_delta_reform(csg_pp / 100.0))
        covered_levers.append("csg_activite_delta")
    are_pct = lever_values.get("travail_assurance_chomage", 0.0)
    if abs(are_pct) > 1e-6:
        active.append(pe_reforms.make_are_delta_reform(are_pct / 100.0))
        covered_levers.append("travail_assurance_chomage")
    rgdu_int = lever_values.get("smic_rgdu_slope", 0.0)
    if rgdu_int > 1e-6:
        d = rgdu_design(rgdu_int)  # 2026 law -> linear relief ending at 2.5 SMIC
        active.append(
            pe_reforms.make_rgdu_slope_reform(
                seuil_sortie_smic=d.seuil_sortie_smic,
                t_min=d.t_min,
                exposant=d.exposant,
                delta_t_max=d.delta_t_max,
            )
        )
        covered_levers.append("smic_rgdu_slope")
    pen_pct = lever_values.get("indexation_pensions", 0.0)
    if abs(pen_pct) > 1e-6:
        active.append(pe_reforms.make_pension_indexation_reform(pen_pct / 100.0))
        covered_levers.append("indexation_pensions")
    ab_rem = min(1.0, max(0.0, lever_values.get("ir_abattement_pensions", 0.0)))
    if ab_rem > 1e-6:
        active.append(_make_pension_allowance_removal_reform(ab_rem))
        covered_levers.append("ir_abattement_pensions")

    if not active:
        return None, []

    class CompositeFrance2040Reform(Reform):
        name = "France 2040 composite statutory reform"

        def apply(self):
            # policyengine-core's Reform.modify_parameters deep-copies the BASELINE parameters on
            # every call, so when several sub-reforms each call it, only the LAST parameter
            # change survives (variable replacements/neutralisations all survive). Without this,
            # the LVT reform's neutralised taxe fonciere kept applying while its new LVT rate,
            # the CSG rise and every other rate change were silently dropped (review finding,
            # 2026-12-19: composite -43.6 bn vs +36.3 bn for the same levers run one by one).
            # Collect every modifier and apply them in sequence, in a single call.
            modifiers = []
            self.modify_parameters = modifiers.append  # instance attribute shadows the method
            try:
                for ref in active:
                    ref.apply(self)
            finally:
                del self.modify_parameters
            if modifiers:

                def _chained(parameters):
                    for fn in modifiers:
                        parameters = fn(parameters)
                    return parameters

                Reform.modify_parameters(self, _chained)

    return CompositeFrance2040Reform, covered_levers


# Couples: share of the household's pension held by the reference person and by the spouse
_COUPLE_PENSION_SPLIT = (0.60, 0.40)


def _pensions_by_person(panel: SyntheticPanel, idx: np.ndarray) -> np.ndarray:
    """Gross yearly pension, EUR: row 0 = reference persons, row 1 = spouses (0 if none)."""
    couple = panel.is_couple[idx].astype(bool)
    total = np.asarray(panel.pension_retraite[idx], dtype=np.float64)
    ref, spouse = _COUPLE_PENSION_SPLIT
    return np.stack([np.where(couple, ref * total, total), np.where(couple, spouse * total, 0.0)])


def _panel_pension_losses(
    panel: SyntheticPanel, idx: np.ndarray, w_sub: np.ndarray, **totals: float
) -> PensionLosses:
    """Budget pension savings split between reference persons (row 0) and spouses (row 1)."""
    age_ref = np.asarray(panel.age_ref[idx], dtype=np.float64)
    return pension_losses(
        _pensions_by_person(panel, idx),
        np.stack([age_ref, np.maximum(20.0, age_ref - 1.0)]),
        np.stack([w_sub, w_sub]),
        **totals,
    )


def _pensions_after_loss(
    pensions: np.ndarray, loss: np.ndarray, indexation_pensions_pp: float = 0.0
) -> np.ndarray:
    """Apply pension cuts before the indexation reform scales them back, clamped at zero."""
    index_factor = 1.0 + indexation_pensions_pp / 100.0
    if index_factor <= 0.0:
        raise ValueError(f"indexation_pensions makes index_factor non-positive: {index_factor}")
    return np.maximum(pensions - loss / index_factor, 0.0)


def _tax_return_share(net_meur: float, gross_md: float) -> float | None:
    """Share of a gross pension saving that households do not lose, because taxes fall too."""
    return round(1.0 - net_meur / (1e3 * gross_md), 3) if gross_md != 0.0 else None


def compute_panel_incidence_with_policyengine(
    panel: SyntheticPanel,
    lever_values: dict[str, float],
    year: int = 2026,
    *,
    sample_stride: int = 4,
    vat_points: float = 0.0,
    lvt_incremental_rate: float = 0.0,
    wage_pass_through: float = EMPLOYER_SSC_WAGE_PASS_THROUGH,
    employer_saving_budget_md: dict[str, float] | None = None,
    lvt_incremental_total_md: float | None = None,
    equinoxe_total_md: float = 0.0,
    legal_age: float = REFERENCE_LEGAL_AGE,
    legal_age_total_md: float = 0.0,
) -> PolicyEngineBridgeResult:
    """Run statutory baseline vs composite reform on the calibrated panel via policyengine-fr.

    Uses ``sample_stride`` (default 4 -> 10,000 representative records across all strata)
    for fast interactive batch execution, or ``sample_stride=1`` for all 40,000 records.

    policyengine-fr does not model consumption, so VAT is added from the VAT incidence table
    (% of disposable income per point, by niveau-de-vie decile): ``vat_points`` is the total
    change in the standard rate (lever + VAT financing). ``lvt_incremental_rate`` is the
    incremental land-value tax as a share of each household's (pre-capitalisation) land value.
    ``wage_pass_through`` is the share of any employer-contribution cut (measured per worker by
    policyengine-fr, minimum-wage relief included) passed on to gross wages in the long run; its
    net value is reported separately and never enters the statutory total.
    ``employer_saving_budget_md`` (lever id -> employers' saving in the budget, Md EUR; negative
    for a contribution increase) sets each lever's total; policyengine-fr gives its distribution.
    ``lvt_incremental_total_md``, when given, sets the incremental land tax's total likewise.
    ``equinoxe_total_md`` and ``legal_age_total_md`` (Md EUR a year, + = pensions saved) are gross
    budget totals, split between people by ``pension_cuts.pension_losses``. They are applied last,
    on top of the statutory reform, so the other columns do not depend on them.
    Households are ranked by niveau de vie (disposable income per consumption unit) with
    person-weighted cut-offs, as Insee does.
    """
    if not np.isfinite(vat_points) or not np.isfinite(lvt_incremental_rate):
        raise ValueError("vat_points and lvt_incremental_rate must be finite")
    if lvt_incremental_rate < 0.0:
        raise ValueError(f"lvt_incremental_rate must be >= 0, got {lvt_incremental_rate}")
    if not 0.0 <= wage_pass_through <= 1.0:
        raise ValueError(f"wage_pass_through must be in [0, 1], got {wage_pass_through}")
    for lid, md in (employer_saving_budget_md or {}).items():
        if not np.isfinite(md):
            raise ValueError(f"employer_saving_budget_md[{lid!r}] must be finite, got {md}")
    if lvt_incremental_total_md is not None and not (
        np.isfinite(lvt_incremental_total_md) and lvt_incremental_total_md >= 0.0
    ):
        raise ValueError(f"lvt_incremental_total_md must be >= 0, got {lvt_incremental_total_md}")
    if not is_policyengine_available():
        return PolicyEngineBridgeResult(
            available=False,
            year=year,
            r_stat_meur=0.0,
            deciles=[],
            pareto_tail=[],
            modelled_tail_note="policyengine-fr not installed in current Python environment",
            vat_points=vat_points,
            lvt_incremental_rate=lvt_incremental_rate,
            wage_pass_through=wage_pass_through,
        )

    from policyengine_core.simulations import SimulationBuilder
    from policyengine_fr import CountryTaxBenefitSystem

    idx = np.arange(0, panel.n_records, sample_stride, dtype=np.int64)
    w_sub = panel.weights[idx] * (float(np.sum(panel.weights)) / float(np.sum(panel.weights[idx])))
    is_tail_sub = panel.is_modelled_tail[idx]

    y_str = str(year)
    prop = _property_tax_inputs(panel, idx, w_sub)
    n_sub = idx.size
    uc = np.zeros(n_sub, dtype=np.float64)
    n_persons = np.zeros(n_sub, dtype=np.float64)
    individus: dict[str, dict[str, dict[str, float | int]]] = {}
    foyers: dict[str, dict[str, object]] = {}
    familles: dict[str, dict[str, object]] = {}
    menages: dict[str, dict[str, object]] = {}

    for i, k in enumerate(idx):
        pid = f"p{i}"
        fid = f"f{i}"
        faid = f"fa{i}"
        mid = f"m{i}"

        couple = bool(panel.is_couple[k])
        n_kids = max(0, int(panel.n_children[k]))
        age_p = round(float(panel.age_ref[k]))
        sal_tot = float(panel.salaire_brut[k])
        pen_tot = float(panel.pension_retraite[k])
        cap_tot = float(panel.revenus_capital[k])
        # Jobseekers: the panel records their replacement income as earned income. Pass the
        # reference person's share to policyengine-fr as unemployment benefit (ARE) so ARE
        # levers and the levies on benefits apply; a spouse's share stays a wage.
        unemployed = int(panel.employment_status[k]) == _STATUS_UNEMPLOYED
        ref_share = 0.60 if couple else 1.0
        are_ref = ref_share * sal_tot if unemployed else 0.0

        if couple:
            sid = f"s{i}"
            individus[pid] = {
                "age": {y_str: age_p},
                "salaire_brut": {y_str: 0.60 * sal_tot - are_ref},
                "allocation_chomage_brute": {y_str: are_ref},
                "pension_retraite": {y_str: _COUPLE_PENSION_SPLIT[0] * pen_tot},
                "revenus_capital": {y_str: 0.50 * cap_tot},
            }
            individus[sid] = {
                "age": {y_str: max(20, age_p - 1)},
                "salaire_brut": {y_str: 0.40 * sal_tot},
                "pension_retraite": {y_str: _COUPLE_PENSION_SPLIT[1] * pen_tot},
                "revenus_capital": {y_str: 0.50 * cap_tot},
            }
            adult_ids = [pid, sid]
            conjoint_ids = [sid]
        else:
            individus[pid] = {
                "age": {y_str: age_p},
                "salaire_brut": {y_str: sal_tot - are_ref},
                "allocation_chomage_brute": {y_str: are_ref},
                "pension_retraite": {y_str: pen_tot},
                "revenus_capital": {y_str: cap_tot},
            }
            adult_ids = [pid]
            conjoint_ids = []

        child_ids: list[str] = []
        n_adults = len(adult_ids)
        uc_i = _UC_FIRST_ADULT + _UC_OTHER_14PLUS * (n_adults - 1)
        for j in range(n_kids):
            cid = f"c{i}_{j}"
            child_ids.append(cid)
            child_age = min(17, 5 + 4 * j)
            uc_i += _UC_OTHER_14PLUS if child_age >= 14 else _UC_CHILD_UNDER_14
            individus[cid] = {
                "age": {y_str: child_age},
                "salaire_brut": {y_str: 0.0},
                "pension_retraite": {y_str: 0.0},
                "revenus_capital": {y_str: 0.0},
            }

        uc[i] = uc_i
        n_persons[i] = n_adults + n_kids

        foyers[fid] = {
            "declarants": adult_ids,
            "personnes_a_charge": child_ids,
            # The panel's rents are DGFiP's net taxable amount: pass them under the real
            # regime with no charges, so taxable = disposable = that amount (the default micro
            # regime would take another 30 % off).
            "revenus_fonciers_bruts": {y_str: float(panel.revenus_fonciers[k])},
            "regime_micro_foncier": {y_str: False},
            # Property wealth, so IFI is computed (and its abolition in S2_IFI/S3_IFI counts).
            "patrimoine_immobilier_residence_principale": {y_str: float(prop["ifi_rp"][k])},
            "patrimoine_immobilier_autre": {y_str: float(prop["ifi_other"][k])},
        }
        familles[faid] = {
            "parents": adult_ids,
            "enfants": child_ids,
        }
        menages[mid] = {
            "personnes_de_reference": [pid],
            "conjoints": conjoint_ids,
            "enfants": child_ids,
            "valeur_terrain_imposable": {y_str: float(panel.valeur_terrain[k])},
            "taxe_fonciere_locale": {y_str: float(0.00716 * panel.valeur_terrain[k])},
            # Taxes the LVT swaps replace (neutralised by S1-S3_IFI), at their published totals.
            "droits_mutation_annualises": {y_str: float(prop["dmto"][k])},
            "taxe_habitation_residence_secondaire": {y_str: float(prop["thrs"][k])},
        }

    # Employer savings are measured one year later: the minimum-wage relief (RGDU) reform
    # reshapes the 2026 curve, which 2025 law does not have. Inputs are repeated for that year.
    y_emp = str(year + 1)

    def _add_employer_year(node: object) -> None:
        if isinstance(node, dict):
            if set(node) == {y_str}:
                node[y_emp] = node[y_str]
            else:
                for child in node.values():
                    _add_employer_year(child)

    for table in (individus, foyers, menages):
        _add_employer_year(table)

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
        # Rank deciles, allocate VAT, and compute % denominators on the Insee disposable-income
        # concept (before property/wealth taxes) so asset-rich, cash-poor households are not
        # dropped into D1. delta_direct stays ndv_ref - ndv_base so reforms still register.
        prop_tax_base = sum(
            (
                np.asarray(sim_base.calculate(var, y_str), dtype=np.float64)
                for var in _INSEE_EXCLUDED_PROPERTY_TAXES
            ),
            np.zeros_like(ndv_base),
        )
        ndv_insee = ndv_base + prop_tax_base

        prop_base_meur = _property_taxes_meur(sim_base, y_str, w_sub)

        reform_cls, active_reforms = _compose_reforms(lever_values)
        if reform_cls is None:
            ndv_ref = ndv_base
            sim_ref = sim_base
            prop_ref_meur = dict(prop_base_meur)
        else:
            tbs_ref = reform_cls(CountryTaxBenefitSystem(strict_years=False))
            sim_ref = SimulationBuilder().build_from_entities(tbs_ref, data)
            ndv_ref = np.asarray(sim_ref.calculate("revenu_disponible", y_str), dtype=np.float64)
            prop_ref_meur = _property_taxes_meur(sim_ref, y_str, w_sub)

        # Benefits that follow prices, one family per household in the panel
        indexed_benefits = sum(
            (
                np.asarray(sim_ref.calculate_add(var, y_str), dtype=np.float64)
                for var in _INDEXED_BENEFITS
            ),
            np.zeros_like(ndv_base),
        )

        # Employer savings, lever by lever, for the long-run wage view. policyengine-fr gives
        # who saves (per worker, net of the minimum-wage relief, under next year's law, where
        # the 2026 relief reform applies); the total is set to the budget's cost of each lever
        # when given, as for VAT (review 2026-12-21: for the relief reform the engine finds
        # 20.8 bn vs a 2.4 bn budget cost, flagged separately).
        def _employer_contrib_by_household(sim) -> np.ndarray:
            per_person = np.asarray(
                sim.calculate("cotisations_patronales", y_emp), dtype=np.float64
            ) - np.asarray(sim.calculate("reduction_generale", y_emp), dtype=np.float64)
            return np.asarray(sim.populations["menage"].sum(per_person), dtype=np.float64)

        is_private = panel.employment_status[idx] == _STATUS_PRIVATE_EMPLOYEE
        employer_saving = np.zeros_like(ndv_base)
        employer_scale: dict[str, float] = {}
        employer_engine_md: dict[str, float] = {}
        active_employer = [lid for lid in _EMPLOYER_LEVERS if lid in active_reforms]
        if active_employer:
            contrib_base = _employer_contrib_by_household(sim_base)
            for lid in active_employer:
                one_cls, _ = _compose_reforms({lid: lever_values[lid]})
                sim_one = SimulationBuilder().build_from_entities(
                    one_cls(CountryTaxBenefitSystem(strict_years=False)), data
                )
                saving = np.where(
                    is_private, contrib_base - _employer_contrib_by_household(sim_one), 0.0
                )
                del sim_one
                engine_md = float(np.sum(w_sub * saving)) / 1e9
                target_md = (employer_saving_budget_md or {}).get(lid)
                if target_md is None:
                    scale = 1.0  # no budget figure: keep the engine's own total
                elif abs(engine_md) > 1e-6 and target_md * engine_md > 0.0:
                    scale = target_md / engine_md  # same direction: budget total, engine split
                else:
                    scale = 0.0  # budget sees no saving, or the two disagree on its sign
                employer_engine_md[lid] = round(engine_md, 2)
                employer_scale[lid] = round(scale, 4)
                employer_saving += scale * saving

        # Pension cuts, one after the other: lower pensions, same reformed law. The engine finds
        # the tax and means-tested benefits that change with them.
        losses = _panel_pension_losses(
            panel,
            idx,
            w_sub,
            equinoxe_total_md=equinoxe_total_md,
            legal_age=legal_age,
            legal_age_total_md=legal_age_total_md,
        )

        def _income_with_lower_pensions(loss: np.ndarray) -> np.ndarray:
            # The indexation reform scales the pensions given here, so the loss is scaled back:
            # otherwise a 2.5 % under-indexation would also shrink the budget's total by 2.5 %.
            lower = _pensions_after_loss(
                pensions, loss, lever_values.get("indexation_pensions", 0.0)
            )
            for i in range(n_sub):
                for row, prefix in enumerate(("p", "s")):
                    person = individus.get(f"{prefix}{i}")
                    if person is not None:
                        person["pension_retraite"][y_str] = float(lower[row, i])
            system = CountryTaxBenefitSystem(strict_years=False)
            sim = SimulationBuilder().build_from_entities(
                system if reform_cls is None else reform_cls(system), data
            )
            return np.asarray(sim.calculate("revenu_disponible", y_str), dtype=np.float64)

        pensions = _pensions_by_person(panel, idx)
        ndv_equinoxe = ndv_ref
        if equinoxe_total_md != 0.0:
            ndv_equinoxe = _income_with_lower_pensions(losses.equinoxe)
        ndv_legal_age = ndv_equinoxe
        if legal_age_total_md != 0.0:
            ndv_legal_age = _income_with_lower_pensions(losses.equinoxe + losses.legal_age)

    delta_direct = ndv_ref - ndv_base
    delta_equinoxe = ndv_equinoxe - ndv_ref
    delta_legal_age = ndv_legal_age - ndv_equinoxe
    r_stat_meur = -float(np.sum(w_sub * delta_direct)) / 1e6 + 0.0

    # Rank by niveau de vie with person-weighted cut-offs (Insee definition).
    ndv_uc = ndv_insee / uc
    w_persons = w_sub * n_persons
    cuts = _weighted_quantile_cuts(ndv_uc, w_persons, [0.1 * d for d in range(1, 10)])
    decile_idx = np.searchsorted(np.asarray(cuts), ndv_uc, side="right")

    # VAT: the incidence table (% of disposable income per point, by niveau-de-vie decile) gives
    # the pattern across deciles; its total is scaled to the households' part of the budget yield
    # (on the panel the raw table alone gives ~54 % of the yield, against 75.8 %).
    vat_pct_per_pt = np.asarray(params_for("tva").incidence_pct_income_per_pt, dtype=np.float64)
    vat_raw_per_pt = (vat_pct_per_pt[decile_idx] / 100.0) * np.maximum(ndv_insee, 0.0)
    raw_total_md = float(np.sum(w_sub * vat_raw_per_pt)) / 1e9
    vat_scale = vat_paid_total_md(1.0) / raw_total_md if raw_total_md > 0.0 else 0.0
    delta_vat = -vat_scale * vat_points * vat_raw_per_pt
    # Pensions and benefits then follow prices, all at the same rate. It applies to pensions
    # before the cuts above, so that this column does not depend on them.
    indexed_income = pensions.sum(axis=0) + indexed_benefits
    index_rate = indexation_rate(indexed_income, w_sub, vat_points=vat_points)
    delta_indexation = index_rate * indexed_income
    # Incremental land-value tax, statutory incidence on land owners.
    delta_lvt = -lvt_incremental_rate * panel.valeur_terrain[idx]
    raw_lvt_md = -float(np.sum(w_sub * delta_lvt)) / 1e9
    if lvt_incremental_total_md is not None and raw_lvt_md > 0.0:
        delta_lvt *= lvt_incremental_total_md / raw_lvt_md  # budget total, land-value split
    delta_total = (
        delta_direct + delta_vat + delta_indexation + delta_lvt + delta_equinoxe + delta_legal_age
    )
    # Long-run view only: the passed-on share of employer savings, as net pay (before IR).
    # Only private employees count above: policyengine-fr applies private-sector employer rates
    # to every wage, but civil servants and the self-employed do not pay them. On private employees
    # alone the engine finds 6 to 8 % more than the budget (2026-12-26, gross wages corrected).
    delta_wage_full = NET_WAGE_SHARE_OF_GROSS * employer_saving
    delta_wage = wage_pass_through * delta_wage_full
    r_wage_full_meur = float(np.sum(w_sub * delta_wage_full)) / 1e6 + 0.0
    delta_long_run = delta_total + delta_wage
    r_wage_meur = float(np.sum(w_sub * delta_wage)) / 1e6 + 0.0
    r_tva_meur = -float(np.sum(w_sub * delta_vat)) / 1e6 + 0.0
    indexation_meur = float(np.sum(w_sub * delta_indexation)) / 1e6 + 0.0
    r_lvt_inc_meur = -float(np.sum(w_sub * delta_lvt)) / 1e6 + 0.0
    r_equinoxe_meur = -float(np.sum(w_sub * delta_equinoxe)) / 1e6 + 0.0
    r_legal_age_meur = -float(np.sum(w_sub * delta_legal_age)) / 1e6 + 0.0

    def _cell(cell_id: str, mask: np.ndarray, *, tail: bool | None = None) -> dict:
        cnt = int(np.sum(mask))
        w_m = float(np.sum(w_sub[mask]))

        def mean(x: np.ndarray) -> float:
            return float(np.sum(w_sub[mask] * x[mask]) / w_m) if w_m > 0 else 0.0

        mean_total = mean(delta_total)
        mean_long_run = mean(delta_long_run)
        mean_base = mean(ndv_insee) if w_m > 0 else 1.0
        return {
            "id": cell_id,
            "unweighted_n": cnt,
            "passes_30_guard": cnt >= MIN_CELL_RECORDS,
            "eur_yr": round(mean_total, 1),
            "eur_yr_direct": round(mean(delta_direct), 1),
            "eur_yr_tva": round(mean(delta_vat), 1),
            "eur_yr_tva_indexation": round(mean(delta_indexation), 1),
            "eur_yr_tvs_incr": round(mean(delta_lvt), 1),
            "eur_yr_equinoxe": round(mean(delta_equinoxe), 1),
            "eur_yr_age_legal": round(mean(delta_legal_age), 1),
            "pct_ndv": round(100.0 * mean_total / max(mean_base, 1.0), 3),
            "eur_yr_salaires_lt": round(mean(delta_wage), 1),
            "eur_yr_long_terme": round(mean_long_run, 1),
            "pct_ndv_long_terme": round(100.0 * mean_long_run / max(mean_base, 1.0), 3),
            "eur_yr_salaires_plein": round(mean(delta_wage_full), 1),
            "pct_salaires_plein": round(100.0 * mean(delta_wage_full) / max(mean_base, 1.0), 4),
            "contains_modelled_tail": (bool(np.any(is_tail_sub[mask])) if tail is None else tail),
        }

    deciles = [_cell(f"D{d + 1}", decile_idx == d) for d in range(10)]
    tail_cuts = _weighted_quantile_cuts(ndv_uc, w_persons, [0.99, 0.999])
    pareto_tail = [
        _cell(label, ndv_uc >= thr, tail=True)
        for label, thr in (("Top 1%", tail_cuts[0]), ("Top 0.1%", tail_cuts[1]))
    ]

    return PolicyEngineBridgeResult(
        available=True,
        year=year,
        r_stat_meur=r_stat_meur,
        deciles=deciles,
        pareto_tail=pareto_tail,
        modelled_tail_note="Strates I5/I6/W3 = points de queue Pareto modélisés (gpinter) ; aucune fiche individuelle affichée.",
        active_reforms=active_reforms,
        vat_points=vat_points,
        r_tva_meur=r_tva_meur,
        vat_scale_to_budget=vat_scale,
        tva_indexation_meur=indexation_meur,
        tva_indexation_rate=index_rate,
        lvt_incremental_rate=lvt_incremental_rate,
        r_lvt_incremental_meur=r_lvt_inc_meur,
        r_equinoxe_meur=r_equinoxe_meur,
        equinoxe_gross_meur=1e3 * equinoxe_total_md,
        equinoxe_scale_to_budget=losses.equinoxe_scale,
        equinoxe_tax_return_share=_tax_return_share(r_equinoxe_meur, equinoxe_total_md),
        legal_age=legal_age,
        r_legal_age_meur=r_legal_age_meur,
        legal_age_gross_meur=1e3 * legal_age_total_md,
        legal_age_tax_return_share=_tax_return_share(r_legal_age_meur, legal_age_total_md),
        wage_pass_through=wage_pass_through,
        r_wage_pass_through_meur=r_wage_meur,
        wage_pass_through_options=list(EMPLOYER_SSC_WAGE_PASS_THROUGH_OPTIONS),
        r_wage_full_meur=r_wage_full_meur,
        employer_saving_engine_md=employer_engine_md,
        employer_scale_to_budget=employer_scale,
        ranking="niveau_de_vie",
        coverage_note=COVERAGE_NOTE,
        property_taxes_base_meur=prop_base_meur,
        property_taxes_reform_meur=prop_ref_meur,
    )
