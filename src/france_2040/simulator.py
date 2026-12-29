"""Unified simulation orchestrator tying 40k panel, policyengine-fr, macro & E1–E12."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np

from france_2040.config import (
    END_YEAR,
    FISCAL_MULTIPLIER,
    GDP_2025_MD,
    GDP_2026_MD,
    HEADLINE_YEAR,
    HOUSEHOLD_LAND_VALUE_MD,
    PENSION_ALLOWANCE_REMOVAL_MD,
    RATE_STAR,
    START_YEAR,
    EpistemicBand,
    FinancementMode,
)
from france_2040.levers import LEVER_BY_ID
from france_2040.macro.age_indexation import share_for, years_added_in
from france_2040.macro.ai_productivity import (
    DEFAULT_AI_CAPTURE,
    AiCapturePreset,
    AiYearEffect,
    ai_capture_scores,
    compute_ai_tfp_path,
    validate_ai_capture,
)
from france_2040.macro.apu_e1_e12 import (
    Restructuring,
    YearlyApuRow,
    find_restructuring,
    project_apu_e1_e12,
)
from france_2040.macro.dividend_response import dividend_response_share
from france_2040.macro.growth_effects import (
    JOBS_CHANNEL,
    EffectSize,
    build_up_share,
    by_channel,
    effect_size,
    growth_effects_pct,
    jobs_effects_pct,
    legal_age_effect_per_year_pct,
    validate_corporate_effect,
)
from france_2040.macro.household_feedback import NO_FEEDBACK, HouseholdFeedback
from france_2040.macro.land_prices import IN_PRICES, land_after_swap_md
from france_2040.macro.lvt_housing import (
    LvtIncrementalState,
    compute_incremental_lvt_state,
    compute_rent_absorption_share,
)
from france_2040.macro.pensions import PensionTailSummary, project_pension_module
from france_2040.macro.profit_shifting import profit_shifting_share
from france_2040.macro.reference_path import (
    DEFAULT_REFERENCE_VARIANT,
    ReferenceVariant,
    gdp_index,
    validate_variant,
)
from france_2040.macro.rgdu_cost import rgdu_static_cost_md
from france_2040.macro.risk_premium import (
    CREDIBLE_DEBT_CUT_PTS,
    DEFAULT_RISK_PREMIUM,
    PANIC,
    RiskPremiumPreset,
    validate_preset,
)
from france_2040.macro.tax_financing import (
    TAX_KINDS,
    gdp_cost_pct_per_pt,
    incidence_by_decile,
    net_share,
    params_for,
    project_tax_financing,
)
from france_2040.panel.generator import SyntheticPanel, build_synthetic_panel
from france_2040.panel.transitions import step_panel_year
from france_2040.parameters import (
    AGE_EROSION_SHARE,
    AGE_LEGAL_COST_MD_PER_YEAR_DOWN,
    AGE_LEGAL_SAVINGS_MD_PER_YEAR_UP,
    BENEFIT_TAX_RETURN_SHARE,
    EQUINOXE_SAVINGS_MD,
    IR_BEHAVIOURAL_EROSION_SHARE,
    REFERENCE_LEGAL_AGE,
    SHARED_YIELD_TO_2026,
    TIER3_ADMIN_SAVINGS_MD_PER_UNIT,
    TIER3_ONDAM_MD_PER_PP,
    TIER3_REGALIEN_ED_MD_PER_UNIT,
    UNEMPLOYMENT_BENEFITS_PER_GDP_PCT,
    YIELD_AF_DEPLAFONNEMENT_MD,
    YIELD_AF_PREMIER_ENFANT_REF_MD,
    YIELD_ARE_MD_PER_PCT,
    YIELD_COTIS_PATRONALES_MD_PER_PT,
    YIELD_CSG_ALL_BASES_MD_PER_PT,
    YIELD_DMTO_MD_PER_PT,
    YIELD_IR_BAREME_MD_PER_PCT,
    YIELD_IR_PLAFOND_QF_MD_PER_MULT,
    YIELD_IS_IMPOTS_PROD_MD_PER_PT,
    YIELD_PFU_MD_PER_PT,
    YIELD_TVA_NORMAL_MD_PER_PT,
    YOUTH_COST_MD,
)
from france_2040.tax_benefit.policyengine_bridge import (
    PolicyEngineBridgeResult,
    compute_panel_incidence_with_policyengine,
)


@dataclass(frozen=True)
class SimulationRequest:
    levers: dict[str, float]
    financement: dict[str, FinancementMode]
    band: EpistemicBand = "central"
    # Productivity gains from AI: off by default, with or without reform (decision of 2026-12-24)
    ai_enabled: bool = False
    # Very pessimistic case: no AI, no growth gain from reforms, growth COST of tax rises kept
    sigma_zero_floor: bool = False
    tier3_haircut: float = 1.0  # realization share [0, 1] applied to positive Tier-3 savings
    lvt_capitalisation_rate: float = IN_PRICES  # part of a land tax that shows in prices
    run_policyengine_microsim: bool = False
    # How the funded-pension transition cost is financed (decision 2026-12-17: debt by default)
    pension_transition_financement: Literal["deficit", "tva", "tva_assiette", "csg"] = "deficit"
    # Reference path every package is measured against (macro/reference_path.py).
    # "commission" (default) = same path as budget_fr_sim_test: EC deficits, no unvoted savings;
    # "officiel" = government PLF 2027 plan, shown for comparison only.
    reference_variant: ReferenceVariant = DEFAULT_REFERENCE_VARIANT
    # Sovereign risk premium on new borrowing (macro/risk_premium.py); on by default
    risk_premium: RiskPremiumPreset = DEFAULT_RISK_PREMIUM
    # Rate on new borrowing before that premium; the site also shows 3.75 and 4.4 %
    base_rate: float = RATE_STAR
    # How far reforms raise France's share of AI gains (macro/ai_productivity.py, docs/AI_CAPTURE.md)
    ai_capture: AiCapturePreset = DEFAULT_AI_CAPTURE
    # Size of the corporate-tax effect on GDP; None = the band's own (macro/growth_effects.py)
    corporate_effect: EffectSize | None = None
    # Share of the gains in life expectancy added to the legal age (macro/age_indexation.py).
    # None = standard rule: two thirds in every reform, nothing without reform; 0 = switched off
    age_indexation: float | None = None

    @property
    def legal_age(self) -> float:
        """The package's own legal age, before any link to life expectancy."""
        return self.levers.get("age_legal", REFERENCE_LEGAL_AGE)

    @property
    def age_index_share(self) -> float:
        return share_for(self.levers, self.age_indexation)

    def years_added_in(self, year: int) -> float:
        """Years added to the legal age, by ``year``, by its link to life expectancy."""
        lowest = REFERENCE_LEGAL_AGE - 2.0  # same floor as macro/pensions.py
        return float(years_added_in(year, max(self.legal_age, lowest), self.age_index_share))


@dataclass(frozen=True)
class SimulationResult:
    request: SimulationRequest
    band: EpistemicBand
    ai_enabled: bool
    apu_rows: list[YearlyApuRow]
    ai_path: list[AiYearEffect]
    pension_summary: PensionTailSummary
    lvt_incremental: LvtIncrementalState
    rent_absorption_2030_tight_pct: float
    tier_breakdown_2040_md: dict[str, float]
    gdp_channels_2040_pct: dict[str, float]
    vat_points: float  # rise of the standard rate: the lever, and what finances tax cuts
    microsim: PolicyEngineBridgeResult | None  # cross-check on the old panel, not published
    final_panel_summary: dict[str, float]
    is_solvent_2056: bool
    # First year when no lender is assumed any more (None: not by 2056), with this run's risk premium
    # and if markets panic. Interest, balance and debt have no meaning after the first one.
    restructuring: Restructuring | None = None
    restructuring_if_panic: Restructuring | None = None
    # Tax-financed transition only: points of rate, gross tax and burden by decile
    transition_tax: dict[str, object] | None = None
    # Lasting effect on GDP by channel, % for each year (AI and passing demand effects aside)
    supply_by_year_pct: dict[str, list[float]] = field(default_factory=dict)


def reference_request_for(request: SimulationRequest) -> SimulationRequest:
    """The no-reform request a scenario must be measured against: same reference path, same
    band and same AI / floor assumptions, so the comparison isolates the policy package."""
    return SimulationRequest(
        levers={},
        financement={},
        band=request.band,
        ai_enabled=request.ai_enabled,
        sigma_zero_floor=request.sigma_zero_floor,
        reference_variant=request.reference_variant,
        risk_premium=request.risk_premium,
        base_rate=request.base_rate,
        ai_capture=request.ai_capture,
    )


def reference_key(req: SimulationRequest) -> tuple[object, ...]:
    # Effective AI, as the simulator applies it (the floor switches AI off)
    effective_ai = req.ai_enabled and not req.sigma_zero_floor
    return (
        req.reference_variant,
        req.band,
        effective_ai,
        req.sigma_zero_floor,
        req.risk_premium,
        req.base_rate,
        # Without AI gains, how much of them France captures changes nothing
        req.ai_capture if effective_ai else None,
    )


_TAX_KIND_OF_LEVER = {"tva_normal": "tva", "csg_activite_delta": "csg"}


def _estimate_lever_impacts_2026_md(
    levers: dict[str, float],
    financement: dict[str, FinancementMode],
    band: EpistemicBand,
    *,
    sigma_zero_floor: bool,
    cap_rate: float,
    tier3_haircut: float = 1.0,
    corporate_effect: EffectSize | None = None,
) -> tuple[
    dict[str, float],
    dict[str, float],
    dict[str, float],
    LvtIncrementalState,
    dict[str, float],
    dict[str, float],
]:
    """Compute annual full-ramp static (T1), macro elasticity (T2), and assumed savings (T3) flows."""

    def shared(lever: str, yield_2025: float) -> float:
        """Yield read from budget_fr_sim_test (2025 euros), in 2026 euros."""
        return levers.get(lever, 0.0) * yield_2025 * SHARED_YIELD_TO_2026

    # Full-ramp static fiscal deltas in 2026 Md EUR (+ improves primary balance, - costs revenue)
    static_by_lever: dict[str, float] = {
        "af_deplafonnement": -YIELD_AF_DEPLAFONNEMENT_MD * levers.get("af_deplafonnement", 0.0),
        "af_premier_enfant_ou_taux": -(levers.get("af_premier_enfant_ou_taux", 0.0) / 0.16)
        * YIELD_AF_PREMIER_ENFANT_REF_MD,
        "ir_plafond_qf": -max(0.0, levers.get("ir_plafond_qf", 1.0) - 1.0)
        * YIELD_IR_PLAFOND_QF_MD_PER_MULT,
        # Mode (a) equal-yield LVT: neutral on total national yield (small household/corporate shift)
        "lvt_scenario": 0.0,
        "ir_bareme_delta": shared("ir_bareme_delta", YIELD_IR_BAREME_MD_PER_PCT),
        "pfu_delta": levers.get("pfu_delta", 0.0) * YIELD_PFU_MD_PER_PT,
        "tva_normal": shared("tva_normal", YIELD_TVA_NORMAL_MD_PER_PT),
        "cotis_patronales_delta": shared(
            "cotis_patronales_delta", YIELD_COTIS_PATRONALES_MD_PER_PT
        ),
        "csg_activite_delta": shared("csg_activite_delta", YIELD_CSG_ALL_BASES_MD_PER_PT),
        "travail_assurance_chomage": -levers.get("travail_assurance_chomage", 0.0)
        * YIELD_ARE_MD_PER_PCT
        * (1.0 - BENEFIT_TAX_RETURN_SHARE),
        # Not linear in intensity: computed on the Insee EQTP wage distribution (macro/rgdu_cost).
        "smic_rgdu_slope": -rgdu_static_cost_md(levers.get("smic_rgdu_slope", 0.0)),
        # Disable #19 DMTO standalone when LVT mode (a) is active
        "dmto_reduction": (
            0.0
            if levers.get("lvt_scenario", 0.0) >= 1.0
            else -levers.get("dmto_reduction", 0.0) * YIELD_DMTO_MD_PER_PT
        ),
        "is_impots_prod": shared("is_impots_prod", YIELD_IS_IMPOTS_PROD_MD_PER_PT),
        # Removal of the 10 % pension allowance, clamped to [0, 1]. No behavioural leakage:
        # pensioners' labour supply does not respond.
        "ir_abattement_pensions": min(1.0, max(0.0, levers.get("ir_abattement_pensions", 0.0)))
        * PENSION_ALLOWANCE_REMOVAL_MD,
    }

    # Tier 3 assumed public-spending savings paths (+ improves primary balance).
    # Positive savings are scaled by tier3_haircut (0.5 on floor, 0.0 in stress view);
    # spending hikes (< 0) stay 100% charged.
    raw_tier3_by_lever: dict[str, float] = {
        "dep_admin_millesfeuille": levers.get("dep_admin_millesfeuille", 0.0)
        * TIER3_ADMIN_SAVINGS_MD_PER_UNIT,
        "ondam": -levers.get("ondam", 0.0) * TIER3_ONDAM_MD_PER_PP,
        "dep_regalien_education": -levers.get("dep_regalien_education", 0.0)
        * TIER3_REGALIEN_ED_MD_PER_UNIT,
        "emploi_jeunes": -levers.get("emploi_jeunes", 0.0) * YOUTH_COST_MD,
    }
    haircut = min(1.0, max(0.0, tier3_haircut))
    tier3_by_lever: dict[str, float] = {
        k: (v * haircut if v > 0.0 else v) for k, v in raw_tier3_by_lever.items()
    }

    # Pension FLOWS (age, indexation, Équinoxe 2025, funded transition) come from the pension module
    # only, year by year (see run_simulation).

    # Behavioural revenue leakage/recovery (E3) proportional to statutory tax shifts
    # Corporate tax: profits moved abroad by a rise, partly brought back by a cut
    is_shifting_share = profit_shifting_share(
        levers.get("is_impots_prod", 0.0), very_pessimistic=sigma_zero_floor
    )
    # Flat tax: fewer dividends paid out after a rise, half as strong a reaction to a cut
    pfu_share = dividend_response_share(
        levers.get("pfu_delta", 0.0), very_pessimistic=sigma_zero_floor
    )
    # Income tax: symmetric, avoidance and timing only; lost activity is in growth_effects.py
    behav_leak = (
        -static_by_lever["ir_bareme_delta"] * IR_BEHAVIOURAL_EROSION_SHARE
        - static_by_lever["pfu_delta"] * pfu_share
        - static_by_lever["is_impots_prod"] * is_shifting_share
    )
    # Behavioural erosion on the age lever (-20% of its savings) is applied year by year in
    # run_simulation from the pension module's age component, so it follows the same ramp.
    # Explicit financement rule for every tax cut
    tva_fund_needed = 0.0
    csg_fund_needed = 0.0
    lvt_fund_needed = 0.0
    dep_fund_requested = 0.0
    total_dep_savings = sum(v for k, v in tier3_by_lever.items() if k != "emploi_jeunes")

    for lid, spec in LEVER_BY_ID.items():
        if not spec.supports_financement:
            continue
        cost = max(0.0, -static_by_lever.get(lid, 0.0))
        if cost <= 0.0:
            continue
        if lid in _TAX_KIND_OF_LEVER:  # a VAT or CSG cut costs less than its gross yield
            cost *= net_share(_TAX_KIND_OF_LEVER[lid])
        elif lid == "is_impots_prod":  # so does a corporate tax cut: some profits come back
            cost *= 1.0 - is_shifting_share
        elif lid == "pfu_delta":  # and a flat-tax cut: more dividends are paid out
            cost *= 1.0 - pfu_share
        mode = financement.get(lid, "deficit")
        if mode == "tva":
            tva_fund_needed += cost
        elif mode == "csg":
            csg_fund_needed += cost
        elif mode == "lvt_incremental":
            lvt_fund_needed += cost
        elif mode == "depenses":
            dep_fund_requested += cost

    # Funding from `depenses` cannot create phantom money above actual #20-#22 savings
    dep_fund_covered = min(dep_fund_requested, max(0.0, total_dep_savings))
    # The base is land at the prices that follow the swap: abolished taxes come back to them in part
    base = land_after_swap_md(levers.get("lvt_scenario", 0.0), in_prices=cap_rate)
    lvt_state = compute_incremental_lvt_state(lvt_fund_needed, v0_md=base, cap_rate=cap_rate)

    # Gross VAT and CSG: the rate is set so that what is left after leakage and indexation covers
    # the cost, as for the Chile transition (macro/tax_financing.py)
    vat_financing_md = tva_fund_needed / net_share("tva")
    csg_financing_md = csg_fund_needed / net_share("csg")
    gross_vat = static_by_lever["tva_normal"] + vat_financing_md
    gross_csg = static_by_lever["csg_activite_delta"] + csg_financing_md
    vat, csg = params_for("tva"), params_for("csg")
    tier2_fiscal = {
        "behavioural_erosion": behav_leak,
        "tax_leakage": -gross_vat * vat.leakage_share - gross_csg * csg.leakage_share,
        # Pensions and benefits follow prices: from the year after the VAT rise
        "vat_indexation": -gross_vat * vat.indexation_clawback_share,
    }

    financement_flows = {
        "tva": vat_financing_md,
        "csg": csg_financing_md,
        "lvt_incremental": lvt_state.net_yield_md,
        # `depenses` is already inside tier3_by_lever (no double-counting); unfinanced excess stays deficit
        "depenses_covered_check": dep_fund_covered,
    }

    # Lasting effects on the level of GDP (% of GDP, full ramp), by result channel
    supply_channels = by_channel(
        growth_effects_pct(
            levers,
            band,
            vat_financing_md=vat_financing_md,
            csg_financing_md=csg_financing_md,
            very_pessimistic=sigma_zero_floor,
            corporate_effect=corporate_effect,
        )
    )
    supply_channels[JOBS_CHANNEL] = sum(
        jobs_effects_pct(
            levers,
            band,
            vat_financing_md=vat_financing_md,
            csg_financing_md=csg_financing_md,
            very_pessimistic=sigma_zero_floor,
        ).values()
    )

    return (
        static_by_lever,
        tier2_fiscal,
        tier3_by_lever,
        lvt_state,
        supply_channels,
        financement_flows,
    )


def _ai_path(
    request: SimulationRequest, levers: dict[str, float], years: list[int]
) -> list[AiYearEffect]:
    return compute_ai_tfp_path(
        years,
        request.band,
        ai_enabled=request.ai_enabled and not request.sigma_zero_floor,
        **ai_capture_scores(levers),
        capture_preset=request.ai_capture,
    )


def _mean_debt_pct(rows: list[YearlyApuRow]) -> float:
    """Average debt after the first year (2027-2056), % of GDP."""
    return sum(r.debt_pct_gdp for r in rows[1:]) / (len(rows) - 1)


def run_simulation(
    request: SimulationRequest,
    *,
    panel: SyntheticPanel | None = None,
    reference_result: SimulationResult | None = None,
    households: HouseholdFeedback = NO_FEEDBACK,
    age_panel: bool = True,
) -> SimulationResult:
    """Execute the unified 2026–2056 micro-macro simulation + 2057–2075 pension tail.

    ``households``: yields, growth dividend and demand found by the household simulation
    (``dynamic/``); by default, the fixed values of the published accounts. ``age_panel=False``
    skips the older household panel, which the accounts do not use."""
    if request.pension_transition_financement not in ("deficit", *TAX_KINDS):
        raise ValueError(
            f"pension_transition_financement must be deficit or one of {TAX_KINDS}, "
            f"got {request.pension_transition_financement!r}"
        )
    validate_variant(request.reference_variant)
    validate_preset(request.risk_premium)
    validate_ai_capture(request.ai_capture)
    validate_corporate_effect(request.corporate_effect)
    if reference_result is not None:
        got, want = reference_key(reference_result.request), reference_key(request)
        if got != want:
            raise ValueError(
                "reference_result does not match this request's reference path and macro "
                f"assumptions (got {got}, need {want}); build it with reference_request_for()"
            )
    if request.run_policyengine_microsim and not age_panel:
        raise ValueError("the household table needs the panel: age_panel must stay True")
    base_panel = None
    if age_panel:
        base_panel = panel if panel is not None else build_synthetic_panel()
    years = list(range(START_YEAR, END_YEAR + 1))
    n_years = len(years)

    (
        static_by_lever,
        tier2_fiscal,
        tier3_by_lever,
        lvt_state,
        supply_channels,
        fin_flows,
    ) = _estimate_lever_impacts_2026_md(
        request.levers,
        request.financement,
        request.band,
        sigma_zero_floor=request.sigma_zero_floor,
        cap_rate=request.lvt_capitalisation_rate,
        tier3_haircut=request.tier3_haircut,
        corporate_effect=request.corporate_effect,
    )

    supply_by_year = {
        k: [v * build_up_share(k, i) for i in range(n_years)] for k, v in supply_channels.items()
    }
    per_year_of_age = legal_age_effect_per_year_pct(
        request.band, very_pessimistic=request.sigma_zero_floor
    )
    supply_by_year["age_legal_participation"] = [
        v + per_year_of_age * request.years_added_in(y)
        for v, y in zip(supply_by_year["age_legal_participation"], years, strict=True)
    ]

    ai_path = _ai_path(request, request.levers, years)

    ex_ante_series: list[float] = []
    fin_series: list[float] = []
    behav_series: list[float] = []
    ys_struct_series: list[float] = []
    benefits_series: list[float] = []  # unemployment benefits saved by the jobs created (Md)
    ai_level_series: list[float] = []
    demand_series: list[float] = []  # contractionary impulse, Md EUR
    cons_ratio_series: list[float] = []  # discretionary consolidation, share of GDP

    total_t1_full = sum(static_by_lever.values())
    total_t3_full = sum(tier3_by_lever.values())
    total_behav_full = tier2_fiscal["behavioural_erosion"]

    def taxes_at(idx: int) -> float:
        """Full-effect yield of taxes and benefits with the population of that year."""
        if not households.yield_ratio:
            return total_t1_full
        return sum(v * households.ratio(lever, idx) for lever, v in static_by_lever.items())

    def financing_at(idx: int) -> float:
        return (
            fin_flows["tva"] * households.ratio("tva_normal", idx)
            + fin_flows["csg"] * households.ratio("csg_activite_delta", idx)
            + fin_flows["lvt_incremental"]
        )

    total_fin_full = financing_at(0)

    # Private-tenant rent absorption (coupled inversely to #17 PLU/ZAN deregulation)
    plu_int = request.levers.get("logement_offre_plu", 0.0)
    abs_tight_2030 = compute_rent_absorption_share(
        4, is_tight_zone=True, plu_dereg_intensity=plu_int
    )

    pension_mode = round(request.levers.get("pension_mode", 0.0))
    pension_summary = project_pension_module(
        pension_mode=pension_mode,
        age_legal=request.legal_age,
        age_index_share=request.age_index_share,
        indexation_pensions_pp=request.levers.get("indexation_pensions", 0.0),
        hlm_cdc_annual_md=request.levers.get("hlm_cdc_transition", 0.0),
        real_return={"prudent": 0.035, "central": 0.045, "ambitieux": 0.055}[request.band],
        rate_d=request.base_rate,
    )

    pension_rows = pension_summary.rows[:n_years]
    pension_reform_series: list[float] = []
    non_demand_series: list[float] = []  # balance effects with no demand effect (Md, nominal)
    debt_only_series: list[float] = []  # ESA 2010 financing: reduces debt, not the deficit
    pension_tax_series: list[float] = []  # optional VAT/CSG financing of the transition
    tauk_series: list[float] = []  # funded-capital sweep booked as APU revenue

    # Tax-financed transition: the levies on funded capital cover the cost first; the VAT or
    # CSG rise covers the remaining NET cost. Pre-pass, because the tax's supply cost builds
    # up over time (macro/tax_financing.py).
    tax_kind = request.pension_transition_financement
    tax_years = None
    cost_size: EffectSize = "centrale"  # growth cost of that tax
    uncovered_debt = 0.0  # principal borrowed when a capped tax cannot cover the need
    repaid_series: list[float] = []  # spare levy capacity used to repay it, by year
    if tax_kind != "deficit":
        net_needs = []
        for idx in range(n_years):
            prow = pension_rows[idx]
            sweep = min(prow.levy_capacity_md, max(0.0, -prow.transition_cost_md))
            net_needs.append(max(0.0, -prow.transition_cost_md - sweep))
        scales_2025 = [gdp_index(y) * GDP_2026_MD / GDP_2025_MD for y in years]
        cost_size = effect_size(
            request.band, is_gain=False, very_pessimistic=request.sigma_zero_floor
        )
        tax_years = project_tax_financing(tax_kind, net_needs, scales_2025, cost_size=cost_size)

    for idx, y in enumerate(years):
        # Equation E2: ex-ante fiscal measures are indexed to reference nominal GDP Yb(t)
        gdp_scale = gdp_index(y)
        yb_idx = GDP_2026_MD * gdp_scale

        # 2026 is initial year (reforms act from 2027, age_legal from 2028)
        ramp = 0.0 if idx == 0 else min(1.0, idx / 4.0)
        ramp_last_year = 0.0 if idx == 0 else min(1.0, (idx - 1) / 4.0)
        ramp_t3 = 0.0 if idx == 0 else min(1.0, idx / 6.0)

        # Pension cuts net of the tax they lose: that is also what retirees lose (demand)
        pension_net_y = pension_rows[idx].reform_effect_md - pension_rows[idx].tax_return_md
        ex_ante_y = (taxes_at(idx) * ramp + total_t3_full * ramp_t3) * gdp_scale + pension_net_y
        pension_reform_series.append(pension_net_y)

        # Funded-pension transition: diverted contributions leave general government. Debt-
        # financed by default; optionally financed by a VAT/CSG rise (which IS contractionary).
        prow = pension_rows[idx]
        transition_y = prow.transition_cost_md
        if request.pension_transition_financement == "deficit":
            # Levies on funded capital repay the transition DEBT (CapiModel rule)
            sweep_y = prow.tauk_sweep_md
            fin_y_pension = 0.0
        else:
            # Tax-financed: no debt is issued. The levies on funded capital still apply and
            # cover the cost first; the VAT/CSG rise covers only the remaining NET cost.
            sweep_y = min(prow.levy_capacity_md, max(0.0, -transition_y))
            # If the tax has a ceiling (base broadening), the uncovered part is borrowed; spare
            # levy capacity repays that borrowing first (CapiModel rule: levy <= debt).
            repay_y = min(uncovered_debt, max(0.0, prow.levy_capacity_md - sweep_y))
            sweep_y += repay_y
            repaid_series.append(repay_y)
            uncovered_debt += tax_years[idx].uncovered_md - repay_y
            # Gross statutory revenue; leakage and indexation clawback are booked as erosion
            fin_y_pension = tax_years[idx].gross_md
        tax_erosion_y = (
            0.0 if tax_years is None else tax_years[idx].leakage_md + tax_years[idx].clawback_md
        )
        # Same for the VAT and CSG levers and for the VAT or CSG that finances a tax cut
        tax_erosion_y -= (
            tier2_fiscal["tax_leakage"] * ramp + tier2_fiscal["vat_indexation"] * ramp_last_year
        ) * gdp_scale
        tax_supply_y = 0.0 if tax_years is None else tax_years[idx].supply_gdp_pct
        non_demand_series.append(transition_y + sweep_y)
        pension_tax_series.append(fin_y_pension)
        tauk_series.append(sweep_y)
        debt_only_series.append(pension_rows[idx].hlm_financing_md)
        fin_y = financing_at(idx) * ramp * gdp_scale + fin_y_pension
        # Jobs created or lost by taxes on labour also change unemployment benefits
        jobs_pct = supply_by_year[JOBS_CHANNEL][idx]
        if tax_years is not None:
            jobs_pct += tax_years[idx].jobs_gdp_pct
        benefits_series.append(UNEMPLOYMENT_BENEFITS_PER_GDP_PCT * jobs_pct / 100.0 * yb_idx)
        behav_y = (
            total_behav_full * ramp * gdp_scale
            + benefits_series[idx]
            - AGE_EROSION_SHARE * (pension_rows[idx].age_effect_md)
            - tax_erosion_y
            + households.receipts(idx)
        )

        # Small rent-absorption land-value recapture feedback when incremental LVT is active
        if fin_flows["lvt_incremental"] > 0.0 and idx >= 1:
            tax_cuts_md = sum(max(0.0, -v) for v in static_by_lever.values())
            fin_y += tax_cuts_md * abs_tight_2030 * 0.08 * ramp * gdp_scale

        ex_ante_series.append(ex_ante_y)
        fin_series.append(fin_y)
        behav_series.append(behav_y)
        ys_struct_series.append(sum(v[idx] for v in supply_by_year.values()) + tax_supply_y)
        ai_level_series.append(ai_path[idx].cumulative_level_pct)
        # Contractionary impulse: multiplier x the year-on-year CHANGE in discretionary
        # consolidation measured as a SHARE OF GDP, re-expressed in current euros (positive =
        # deficit cut = lower demand). A policy held constant as a share of GDP gives zero
        # impulse. The APU loop turns it into a GDP loss. Sign convention enforced by
        # tests/test_directions.py.
        # Demand: the NET tax (leakage is never collected; the clawback is paid back to
        # households), with the same multiplier for VAT and CSG (no stable differential).
        cons_ratio = (ex_ante_y + fin_y - tax_erosion_y) / yb_idx
        prev_ratio = cons_ratio_series[idx - 1] if idx > 0 else 0.0
        cons_ratio_series.append(cons_ratio)
        demand_series.append(FISCAL_MULTIPLIER * (cons_ratio - prev_ratio) * yb_idx)

    ref_apu = reference_result.apu_rows if reference_result is not None else None
    credible = False

    def project(preset: str, *, reform: bool = True) -> list[YearlyApuRow]:
        """The public accounts with this package, or without any reform, for one risk premium."""
        zero = [0.0] * n_years
        ai_level = ai_level_series
        if not reform:
            ai_level = [e.cumulative_level_pct for e in _ai_path(request, {}, years)]
        return project_apu_e1_e12(
            ex_ante_by_year_md=ex_ante_series if reform else zero,
            financement_by_year_md=fin_series if reform else zero,
            behav_by_year_md=behav_series if reform else zero,
            ys_structural_pct_by_year=ys_struct_series if reform else zero,
            ai_level_pct_by_year=ai_level,
            contractionary_impulse_by_year_md=demand_series if reform else zero,
            non_demand_balance_by_year_md=non_demand_series if reform else zero,
            debt_only_financing_by_year_md=debt_only_series if reform else zero,
            reference_rows=ref_apu if reform else None,
            reference_variant=request.reference_variant,
            risk_premium_preset=preset,
            credible=credible,
            base_rate=request.base_rate,
        )

    # Lenders charge a credible package less (macro/risk_premium.py). Judged without any premium.
    if any(request.levers.values()):
        cut = _mean_debt_pct(project("aucune", reform=False)) - _mean_debt_pct(project("aucune"))
        credible = cut >= CREDIBLE_DEBT_CUT_PTS
    apu_rows = project(request.risk_premium)

    # Advance 40,000-household longitudinal panel from 2026 to 2056
    cur_panel = base_panel
    # The RGDU redesign (smic_rgdu_slope) no longer adds to reallocation (decision 2026-12-22).
    reallocation = min(
        1.0,
        0.4 * request.levers.get("travail_licenciement", 0.0)
        + 0.25 * max(0.0, -request.levers.get("travail_assurance_chomage", 0.0)) / 20.0,
    )
    capi_share = 0.0 if pension_mode in (0, 1) else (0.14 if pension_mode == 2 else 0.75)
    for idx in range(1, n_years if age_panel else 1):
        cur_panel = step_panel_year(
            cur_panel,
            years[idx],
            nominal_wage_growth=gdp_index(years[idx]) / gdp_index(years[idx - 1]) - 1.0,
            ai_tfp_pp=ai_path[idx].realized_tfp_pp,
            labour_reallocation_score=reallocation,
            immigration_selection=request.levers.get("immigration_selection", 0.0),
            target_age_legal=request.legal_age + request.years_added_in(years[idx]),
            pension_capi_share=capi_share,
            capi_nominal_return=0.065,
        )

    # Financing is in 2026 euros, yields in 2025 euros
    vat_points = request.levers.get("tva_normal", 0.0) + (
        fin_flows["tva"] / (params_for("tva").yield_md_per_pt_2025 * SHARED_YIELD_TO_2026)
    )
    microsim = None
    if request.run_policyengine_microsim:
        # Household table: the levers, plus the taxes that finance tax cuts (VAT, CSG and
        # incremental land-value tax), which households pay too.
        microsim_levers = dict(request.levers)
        # Same floor of two years below current law as macro/pensions.py. The table shows the
        # measures in place in 2040: the age reached by then
        age_shift = max(request.legal_age - REFERENCE_LEGAL_AGE, -2.0) + request.years_added_in(
            HEADLINE_YEAR
        )
        csg_fin_pts = fin_flows["csg"] / (
            params_for("csg").yield_md_per_pt_2025 * SHARED_YIELD_TO_2026
        )
        if csg_fin_pts > 1e-9:
            microsim_levers["csg_activite_delta"] = (
                microsim_levers.get("csg_activite_delta", 0.0) + csg_fin_pts
            )
        lvt_inc_rate = (
            # Share of land at its present price
            lvt_state.net_yield_md / HOUSEHOLD_LAND_VALUE_MD / SHARED_YIELD_TO_2026
            if lvt_state.net_yield_md > 0.0
            else 0.0
        )
        microsim = compute_panel_incidence_with_policyengine(
            base_panel,
            microsim_levers,
            year=2025,
            vat_points=vat_points,
            lvt_incremental_rate=lvt_inc_rate,
            # Employers' saving in the budget: minus the lever's static yield (a cut costs).
            # The RGDU redesign has no long-run wage effect in the household table (see
            # _EMPLOYER_LEVERS in the bridge); its cost reaches households through its financing.
            employer_saving_budget_md={
                "cotis_patronales_delta": -static_by_lever.get("cotis_patronales_delta", 0.0)
                / SHARED_YIELD_TO_2026,  # the household table is in 2025 euros
            },
            # In 2025 euros too, like the cuts it finances
            lvt_incremental_total_md=(
                lvt_state.net_yield_md / SHARED_YIELD_TO_2026 if lvt_inc_rate > 0.0 else None
            ),
            # Full-effect savings, as the budget books them. The legal-age saving is net of the
            # share that comes back as unemployment, sickness or minimum-income benefits.
            equinoxe_total_md=EQUINOXE_SAVINGS_MD if pension_mode in (1, 3) else 0.0,
            legal_age=REFERENCE_LEGAL_AGE + age_shift,
            legal_age_total_md=(1.0 - AGE_EROSION_SHARE)
            * age_shift
            * (
                AGE_LEGAL_SAVINGS_MD_PER_YEAR_UP
                if age_shift >= 0.0
                else AGE_LEGAL_COST_MD_PER_YEAR_DOWN
            ),
        )

    idx_2040 = HEADLINE_YEAR - START_YEAR
    gdp_scale_2040 = gdp_index(HEADLINE_YEAR)
    row_2040 = apu_rows[idx_2040]
    row_2056 = apu_rows[-1]
    gdp_2040_channels = {
        **{k: round(v[idx_2040], 3) for k, v in supply_by_year.items()},
        # Growth cost of the tax that finances the Chile transition, booked year by year
        "transition_tax": round(tax_years[idx_2040].supply_gdp_pct, 3) if tax_years else 0.0,
        "ai_tfp_level": round(ai_path[idx_2040].cumulative_level_pct, 3),
        "cyclical_demand": round(row_2040.yd_pct, 3),
        "total_vs_ref_pct": round(row_2040.ys_pct + row_2040.yd_pct, 3),
        "gdp_gain_md_eur": round(row_2040.gdp_md - row_2040.yb_md, 2),
    }

    # All tier breakdown figures are deflated to real 2026 Md EUR. Use `cause_supply_vs_ref_md`
    # (incremental supply effect vs reference) so baseline AI supply stabilisers already in the
    # reference path are never double-counted.
    tier_2040 = {
        "tier1_statutory_md": round(total_t1_full + total_fin_full, 2),
        "tier2_macro_md": round(
            pension_reform_series[idx_2040] / gdp_scale_2040
            + sum(tier2_fiscal.values())
            - AGE_EROSION_SHARE * pension_summary.rows[idx_2040].age_effect_md / gdp_scale_2040
            + benefits_series[idx_2040] / gdp_scale_2040
            + row_2040.cause_supply_vs_ref_md / gdp_scale_2040,
            2,
        ),
        "pension_transition_md": round(
            (non_demand_series[idx_2040] - tauk_series[idx_2040]) / gdp_scale_2040, 2
        ),
        "pension_tauk_sweep_md": round(tauk_series[idx_2040] / gdp_scale_2040, 2),
        # NET of leakage and indexation clawback, so the tiers still add up to the balance
        "pension_transition_tax_md": round(
            (
                pension_tax_series[idx_2040]
                - (
                    0.0
                    if tax_years is None
                    else tax_years[idx_2040].leakage_md + tax_years[idx_2040].clawback_md
                )
            )
            / gdp_scale_2040,
            2,
        ),
        "tier3_assumed_savings_md": round(total_t3_full, 2),
        "tier3_haircut": round(min(1.0, max(0.0, request.tier3_haircut)), 2),
    }

    final_panel_summary = _panel_summary(cur_panel) if age_panel else {}

    # Solvency definition: Maastricht deficit <= 3.0% GDP by 2056 & debt-ratio trajectory bounded/declining
    restructuring = find_restructuring(apu_rows)
    is_solvent = (
        restructuring is None
        and row_2056.maastricht_balance_pct_gdp >= -3.0
        and row_2056.debt_pct_gdp <= apu_rows[-6].debt_pct_gdp + 0.5
    )

    return SimulationResult(
        request=request,
        band=request.band,
        ai_enabled=request.ai_enabled and not request.sigma_zero_floor,
        apu_rows=apu_rows,
        ai_path=ai_path,
        pension_summary=pension_summary,
        lvt_incremental=lvt_state,
        rent_absorption_2030_tight_pct=round(100.0 * abs_tight_2030, 2),
        tier_breakdown_2040_md=tier_2040,
        gdp_channels_2040_pct=gdp_2040_channels,
        vat_points=round(vat_points, 4),
        microsim=microsim,
        final_panel_summary=final_panel_summary,
        is_solvent_2056=is_solvent,
        restructuring=restructuring,
        restructuring_if_panic=find_restructuring(project(PANIC)),
        transition_tax=_transition_tax_summary(
            tax_kind, tax_years, years, repaid_series, cost_size
        ),
        supply_by_year_pct={
            **supply_by_year,
            "transition_tax": [t.supply_gdp_pct for t in tax_years]
            if tax_years
            else [0.0] * n_years,
        },
    )


def _panel_summary(panel: SyntheticPanel) -> dict[str, float]:
    w = panel.weights
    return {
        "year": float(panel.year),
        "mean_wage_eur": round(float(np.sum(w * panel.salaire_brut) / np.sum(w)), 1),
        "mean_capi_pot_eur": round(float(np.sum(w * panel.pot_capi_eur) / np.sum(w)), 1),
        "retiree_share": round(float(np.sum(w * (panel.employment_status == 4)) / np.sum(w)), 4),
    }


def _transition_tax_summary(kind, tax_years, years, repaid, cost_size) -> dict[str, object] | None:
    """What the user needs to judge a tax-financed transition: the rate, the burden by
    decile in the peak year and later, and whether the rate is beyond the validated range."""
    if tax_years is None:
        return None
    p = params_for(kind)
    points = [round(t.points, 3) for t in tax_years]
    show = [y for y in (2027, 2030, 2040) if y in years]
    return {
        "kind": kind,
        "label": p.label,
        "years": list(years),
        "points_by_year": points,
        "gross_md_by_year": [round(t.gross_md, 2) for t in tax_years],
        "leakage_md_by_year": [round(t.leakage_md, 2) for t in tax_years],
        "clawback_md_by_year": [round(t.clawback_md, 2) for t in tax_years],
        "uncovered_md_by_year": [round(t.uncovered_md, 2) for t in tax_years],
        "uncovered_repaid_md_by_year": [round(r, 2) for r in repaid],
        "hard_max_pts": p.hard_max_pts,
        "unit_label": p.unit_label,
        "supply_gdp_pct_by_year": [round(t.supply_gdp_pct, 3) for t in tax_years],
        "incidence_pct_income_by_decile": {
            str(y): incidence_by_decile(kind, tax_years[years.index(y)].points) for y in show
        },
        "validated_max_pts": p.validated_max_pts,
        "params": {
            "yield_md_per_pt_2025": p.yield_md_per_pt_2025,
            "leakage_share": p.leakage_share,
            "indexation_clawback_share": p.indexation_clawback_share,
            "sigma_gdp_pct_per_pt": round(sum(gdp_cost_pct_per_pt(kind, cost_size)), 5),
        },
        "years_beyond_validated_range": [
            y for y, pt in zip(years, points, strict=True) if pt > p.validated_max_pts
        ],
    }
