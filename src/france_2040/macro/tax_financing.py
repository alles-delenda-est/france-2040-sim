"""How the taxes that can finance the funded-pension transition differ: a rise in the standard
VAT rate, the removal of the reduced VAT rates (base broadening), and a CSG rise.

Both taxes are asked to cover the same NET cost (what the levies on funded capital leave
uncovered). They differ in four sourced ways; see docs/TRANSITION_TAX_FINANCING.md:

1. Yield per point of rate (whole economy, 2025 euros).
2. Leakage: part of the statutory yield is never collected (fraud, avoidance).
3. Indexation clawback (VAT only): VAT raises consumer prices; pensions and CPI-indexed
   benefits are revalued, so part of the yield is paid back out from the second year.
4. Long-run supply cost: each point lowers the GDP level, building up over ~5 years. CSG also costs
   jobs, more slowly (10 years), and therefore unemployment benefits.

The short-run demand multiplier is deliberately the SAME for both: French and euro-area
estimates disagree on the sign of the difference (Mésange vs Coenen et al.), so the model
does not invent one.

The gross tax needed is solved so that, after leakage and clawback, the net revenue equals
the net cost:  net = gross * (1 - leakage - clawback).

The same shares apply to the VAT and CSG levers and to the VAT or CSG that finances a tax cut
(simulator.py), so a point of tax is worth the same wherever it is used.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

from france_2040.macro.growth_effects import EffectSize, size_index
from france_2040.parameters import (
    CSG_AVOIDANCE_SHARE,
    GROWTH_EFFECT_RANGES,
    JOBS_EFFECT_RANGES,
    VAT_INDEXATION_CLAWBACK_SHARE,
    VAT_LEAKAGE_SHARE,
    YIELD_CSG_ALL_BASES_MD_PER_PT,
    YIELD_TVA_NORMAL_MD_PER_PT,
)
from france_2040.shared_assumptions import shared_value

TaxKind = Literal["tva", "tva_assiette", "csg"]
TAX_KINDS: tuple[TaxKind, ...] = ("tva", "tva_assiette", "csg")
# The jobs effect closes 1/10 of the gap each year (two thirds after 10 years). The source reaches
# the full effect in 10 years, in a straight line.
JOBS_LAG_YEARS = shared_value("emploi.u.lag.coin")


@dataclass(frozen=True)
class TaxFinancingParams:
    label: str
    yield_md_per_pt_2025: float  # Md EUR per +1 pt of rate, 2025 euros
    leakage_share: float  # share of statutory yield not collected
    indexation_clawback_share: float  # share of yield paid back via CPI indexation (year 2+)
    lever: str  # the lever whose growth and jobs effects it shares (parameters.py)
    lever_pts: float  # points of that lever that one point of this tax is worth, in revenue
    sigma_lag_years: float  # years for the supply effect to build up (partial adjustment)
    validated_max_pts: float  # beyond this the elasticities are extrapolated far out of sample
    incidence_pct_income_per_pt: tuple[float, ...]  # D1..D10, % of disposable income per pt
    # Physical ceiling on "points" (None = no ceiling). Beyond it the remaining need is NOT
    # covered by the tax and stays as borrowing (reported as `uncovered_md`).
    hard_max_pts: float | None = None
    unit_label: str = "pt"  # what one "point" is, for display


TAX_FINANCING: dict[TaxKind, TaxFinancingParams] = {
    # VAT, standard 20 % rate. Yield: DG Trésor, read from budget_fr_sim_test (7.5 Md/pt).
    # That yield is already net of the VAT paid by public bodies (8.9 Md/pt gross).
    # Leakage: EU VAT compliance gap (EC DG TAXUD), 0.03. Clawback through pension and benefit
    # revaluation: IPP (June 2025) finds 21 % of the net yield of one point on all four rates at 0.80
    # pass-through; its table A2.2 gives about 18 % for the standard rate alone (22 % at full).
    # Supply: -0.12 % GDP per point, lag 5 years (budget_fr_sim_test sigma-fiscal.md).
    # Incidence: policyengine-fr microsimulation, static (before the indexation offset).
    "tva": TaxFinancingParams(
        label="TVA (taux normal)",
        yield_md_per_pt_2025=YIELD_TVA_NORMAL_MD_PER_PT,
        leakage_share=VAT_LEAKAGE_SHARE,
        indexation_clawback_share=VAT_INDEXATION_CLAWBACK_SHARE,
        lever="tva_normal",
        lever_pts=1.0,
        sigma_lag_years=5.0,
        validated_max_pts=5.0,
        incidence_pct_income_per_pt=(0.41, 0.40, 0.38, 0.38, 0.38, 0.37, 0.36, 0.34, 0.32, 0.21),
    ),
    # VAT base broadening: move the reduced rates (10 %, 5.5 %, 2.1 %) towards 20 %. One
    # "point" = 1 % of the way to full alignment; 100 = every reduced rate at 20 % (hard ceiling).
    # Ceiling: CPO (Feb 2023) 47 Md forgone through all reduced rates, scaled to 2025 household
    # consumption (x1.13) -> 53 Md (MED). Cross-check: the INSEE BDF basket in policyengine-fr
    # (insee_bdf_vat_shares.json) gives 65 Md static, households only (upper bound).
    # Exemptions (health, education, finance, rents) are NOT included: most are mandatory under
    # the EU VAT Directive (arts. 132 and 135), and rents are partly imputed.
    # Leakage 0.05 > standard rate: restaurants and renovation are cash-intensive (LOW).
    # Clawback 0.20, as for the standard rate, probably a little low: IPP's weights give about 28 %
    # more CPI per euro raised, so 23 to 28 % (LOW).
    # Supply: same GDP cost per euro as the standard rate (-0.12 % per 7.5 Md); the Mirrlees
    # Review argues a uniform rate is more efficient, so this is conservative (LOW).
    # Incidence: BDF basket by decile, per euro raised relative to the standard rate
    # (D1 x1.47 ... D10 x0.76), applied to the policyengine-fr standard-rate vector. Removing
    # reduced rates is MORE regressive per euro than raising the standard rate.
    "tva_assiette": TaxFinancingParams(
        label="TVA : suppression des taux réduits",
        yield_md_per_pt_2025=0.53,
        leakage_share=0.05,
        indexation_clawback_share=VAT_INDEXATION_CLAWBACK_SHARE,
        lever="tva_normal",
        lever_pts=0.53 / YIELD_TVA_NORMAL_MD_PER_PT,
        sigma_lag_years=5.0,
        validated_max_pts=100.0,
        incidence_pct_income_per_pt=(
            0.0425,
            0.0385,
            0.0338,
            0.0312,
            0.0288,
            0.0262,
            0.0238,
            0.0213,
            0.0189,
            0.0112,
        ),
        hard_max_pts=100.0,
        unit_label="% d'alignement",
    ),
    # CSG, all bases (activity 67 %, replacement incomes 22 %, capital 11 % of a marginal
    # point; CCSS Oct 2026). Yield: FIPECO 17 Md/pt. Leakage 0.003: avoidance only, because the
    # labour-supply response is booked separately in sigma. Supply: -0.34 % GDP
    # per point, lag 5 years. No CPI effect. Incidence: policyengine-fr, static.
    "csg": TaxFinancingParams(
        label="CSG (toutes assiettes)",
        yield_md_per_pt_2025=YIELD_CSG_ALL_BASES_MD_PER_PT,
        leakage_share=CSG_AVOIDANCE_SHARE,
        indexation_clawback_share=0.0,
        lever="csg_activite_delta",
        lever_pts=1.0,
        sigma_lag_years=5.0,
        validated_max_pts=4.0,
        incidence_pct_income_per_pt=(0.08, 0.26, 0.63, 1.04, 1.13, 1.10, 1.14, 1.13, 1.09, 1.23),
    ),
}


def params_for(kind: str) -> TaxFinancingParams:
    if kind not in TAX_FINANCING:
        raise ValueError(f"unknown transition tax {kind!r}; expected one of {TAX_KINDS}")
    return TAX_FINANCING[kind]  # type: ignore[index]


def gdp_cost_pct_per_pt(kind: str, size: EffectSize = "centrale") -> tuple[float, float]:
    """Long-run effect of one point on the level of GDP, in % (negative = loss): through hours
    worked, and through jobs."""
    p, i = params_for(kind), size_index(size)
    hours = -GROWTH_EFFECT_RANGES[p.lever][i] * p.lever_pts
    return hours, -JOBS_EFFECT_RANGES[p.lever][i] * p.lever_pts


def net_share(kind: str) -> float:
    """Share of the gross yield left after leakage and indexation, once both are in full effect."""
    p = params_for(kind)
    return 1.0 - p.leakage_share - p.indexation_clawback_share


@dataclass(frozen=True)
class TaxFinancingYear:
    gross_md: float  # statutory revenue raised
    leakage_md: float  # not collected
    clawback_md: float  # paid back through indexation
    points: float  # points of rate applied (capped at hard_max_pts)
    supply_gdp_pct: float  # cumulative GDP level effect, %, jobs included
    jobs_gdp_pct: float  # of which through jobs
    uncovered_md: float = 0.0  # net need the tax cannot cover (stays as borrowing)


def project_tax_financing(
    kind: str,
    net_need_md: list[float],
    gdp_scale_vs_2025: list[float],
    *,
    cost_size: EffectSize = "centrale",
) -> list[TaxFinancingYear]:
    """Year-by-year gross tax, rate points and supply cost for a given net need.

    `net_need_md[i]` is the cost the tax must cover in year i (>= 0, nominal Md EUR);
    `gdp_scale_vs_2025[i]` converts the 2025 yield per point to year-i euros.
    `cost_size`: low, central or high growth cost (the band's).
    The clawback starts in the second consecutive year the tax is in force (revaluation lag).
    The supply cost adjusts gradually (1/lag of the gap each year), so it peaks a year or two
    after the rate does and fades as the rate falls; jobs react more slowly than hours. The tax is fixed in euros: the supply loss
    reaches the public accounts through the automatic stabilisers, not by shrinking the base.
    """
    if len(net_need_md) != len(gdp_scale_vs_2025):
        raise ValueError("net_need_md and gdp_scale_vs_2025 must have the same length")
    p = params_for(kind)
    out: list[TaxFinancingYear] = []
    hours_per_pt, jobs_per_pt = gdp_cost_pct_per_pt(kind, cost_size)
    hours = jobs = 0.0
    years_in_force = 0
    for need, scale in zip(net_need_md, gdp_scale_vs_2025, strict=True):
        # Written this way round so that NaN is refused too (every comparison with NaN is false).
        if not (0.0 <= need < math.inf and 0.0 < scale < math.inf):
            raise ValueError("need must be finite and >= 0, GDP scale finite and > 0")
        # Consecutive years in force: the indexation clawback restarts after a gap
        years_in_force = years_in_force + 1 if need > 0.0 else 0
        claw = p.indexation_clawback_share if years_in_force >= 2 else 0.0
        net_share = 1.0 - p.leakage_share - claw
        gross = need / net_share if need > 0.0 else 0.0
        points = gross / (p.yield_md_per_pt_2025 * scale)
        uncovered = 0.0
        if p.hard_max_pts is not None and points > p.hard_max_pts:
            points = p.hard_max_pts
            gross = points * p.yield_md_per_pt_2025 * scale
            uncovered = need - gross * net_share
        hours += (hours_per_pt * points - hours) / p.sigma_lag_years
        jobs += (jobs_per_pt * points - jobs) / JOBS_LAG_YEARS
        out.append(
            TaxFinancingYear(
                gross_md=gross,
                leakage_md=gross * p.leakage_share,
                clawback_md=gross * claw,
                points=points,
                supply_gdp_pct=hours + jobs,
                jobs_gdp_pct=jobs,
                uncovered_md=uncovered,
            )
        )
    return out


def incidence_by_decile(kind: str, points: float) -> list[float]:
    """Static burden by decile, % of disposable income, for a given number of points."""
    p = params_for(kind)
    return [round(v * points, 3) for v in p.incidence_pct_income_per_pt]
