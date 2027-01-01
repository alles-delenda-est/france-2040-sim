"""Single reconciled parameter catalogue for France 2040.

Every static fiscal yield, pension sensitivity, Tier-3 assumption, behavioural erosion share,
and uncertainty band multiplier used across the orchestrator, pension module, and web export
is defined here once with its epistemic status ("sourced" vs "assumption"), plausible bounds,
and provenance. Values shared with ``budget_fr_sim_test`` are read from its export, never retyped
(``shared_assumptions.py``); the pension transitions come from ``CapiModel``.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

from france_2040.shared_assumptions import (
    shared_growth_effect,
    shared_range,
    shared_reference,
    shared_value,
)

EpistemicStatus = Literal["sourced", "assumption"]


@dataclass(frozen=True)
class ParameterEntry:
    id: str
    category: str
    label: str
    value: float
    unit: str
    epistemic_status: EpistemicStatus
    bounds: tuple[float, float] | None
    source: str
    notes: str


# ---------------------------------------------------------------------------------------------
# 1. Static Tier-1 fiscal yields (2026 EUR Md/yr at full ramp, per +1 unit of lever)
# Names in "rend." are read from budget_fr_sim_test, in 2025 euros. simulator.py raises them to
# 2026 with SHARED_YIELD_TO_2026, so that they weigh the same share of GDP in both simulators.
# The others are 2026 euros: DGFiP / PLF 2026 / DSS
# ---------------------------------------------------------------------------------------------
SHARED_YIELD_TO_2026: float = shared_reference("pib_md")[2026] / shared_value("base.pib.2025")
YIELD_AF_DEPLAFONNEMENT_MD: float = 1.0
YIELD_AF_PREMIER_ENFANT_REF_MD: float = 3.2  # cost at +0.16 BMAF
YIELD_IR_PLAFOND_QF_MD_PER_MULT: float = 1.9  # cost per +1.0 multiplier above 1.0
YIELD_IR_BAREME_MD_PER_PCT: float = shared_value("rend.ir")
YIELD_PFU_MD_PER_PT: float = shared_value("rend.pfu")
YIELD_TVA_NORMAL_MD_PER_PT: float = shared_value("rend.tva_normal")
YIELD_COTIS_PATRONALES_MD_PER_PT: float = shared_value("rend.cotis")
YIELD_CSG_ALL_BASES_MD_PER_PT: float = shared_value("rend.csg")
YIELD_ARE_MD_PER_PCT: float = 0.37
# RGDU redesign (lever smic_rgdu_slope): the static cost is computed by
# france_2040.macro.rgdu_cost from the sourced inputs below (decision 2026-12-22: linear relief
# ending at 2.5 SMIC, rate at the SMIC -4.05 pts, no floor). COST_SMIC_RGDU_SLOPE_MD is the
# full-intensity result, shown in the catalogue; a test keeps it equal to the computation.
COST_SMIC_RGDU_SLOPE_MD: float = 2.14
# Insee, Base Tous salaries 2023, private sector, net monthly pay in full-time equivalent
# (Insee Premiere, https://www.insee.fr/fr/statistiques/8270416). Pay here includes bonuses and
# overtime, the concept on which the relief is computed (annual gross remuneration).
RGDU_EQTP_NET_D1_2023_EUR: float = 1_512.0
RGDU_EQTP_NET_D5_2023_EUR: float = 2_183.0
RGDU_EQTP_NET_D9_2023_EUR: float = 4_302.0
RGDU_SMIC_NET_MONTHLY_2023_EUR: float = 1_383.08  # SMIC net from 1 May 2023
# General relief envelope, 2026 law: 75.4 Md EUR in 2024 (vie-publique 295634), 76.8 for 2025.
RGDU_RELIEF_ENVELOPE_MD: float = 75.0
YIELD_DMTO_MD_PER_PT: float = 0.138
YIELD_IS_IMPOTS_PROD_MD_PER_PT: float = shared_value("rend.is")
# Removal of the 10 % pension allowance: 5.0 Md EUR (CGI art. 158-5-a, Voies et moyens). The path
# without reform already holds 1.2 to 1.4 of it: the draft 2027 budget capped the allowance at
# 3,000 EUR per household, and the Commission's forecast counts that measure (press figures).
PENSION_ALLOWANCE_IN_REFERENCE_MD: float = 1.3
PENSION_ALLOWANCE_REMOVAL_MD: float = 5.0 - PENSION_ALLOWANCE_IN_REFERENCE_MD

# ---------------------------------------------------------------------------------------------
# 2. Pension & age parameters (2026 EUR Md/yr)
# ---------------------------------------------------------------------------------------------
# Équinoxe 2025: rates by pension bracket x pensions paid in each bracket (decision of 2026-12-24).
EQUINOXE_SAVINGS_MD: float = 17.7
# Gross direct pensions paid a year by monthly pension: up to 1,800 EUR, 2,000, 2,500, 3,000, 4,000
# and above. DREES 2026 edition, chart 4a (end 2020), raised to 2026: docs/HOUSEHOLD_PENSION_CUTS.md
EQUINOXE_PENSIONS_BY_BRACKET_MD: tuple[float, ...] = (121.1, 27.3, 66.3, 50.9, 54.3, 49.3)
AGE_LEGAL_SAVINGS_MD_PER_YEAR_UP: float = shared_value("rend.age_legal.hausse")
AGE_LEGAL_COST_MD_PER_YEAR_DOWN: float = shared_value("rend.age_legal.baisse")
PENSION_INDEXATION_MD_PER_PP: float = 4.35  # reconciled from 8.2 (1 pp uniform on ~435 Md base)
SWEDEN_COST_FACTOR: float = 0.45  # unsourced reduced-form Sweden PPM transition factor

# ---------------------------------------------------------------------------------------------
# 3. Tier-3 assumed spending paths & their haircut in the very pessimistic case
# ---------------------------------------------------------------------------------------------
TIER3_ADMIN_SAVINGS_MD_PER_UNIT: float = 4.2
# 1 % of public health spending (2025 euros in the shared file), as in the budget simulator
TIER3_ONDAM_MD_PER_PP: float = shared_value("base.cofog.sante") / 100 * SHARED_YIELD_TO_2026
TIER3_REGALIEN_ED_MD_PER_UNIT: float = 3.5
FLOOR_TIER3_HAIRCUT: float = 0.5  # very pessimistic case: half of the positive Tier-3 savings

# ---------------------------------------------------------------------------------------------
# 4. Behavioural offsets, uncertainty bands & land ceiling guard
# ---------------------------------------------------------------------------------------------
# Income tax: share of a rise lost because income escapes the tax, net of the 20 % that other taxes
# recover (Patrick, 2026-12-24: 10 %, range 3 to 20 %, docs/INCOME_TAX_RESPONSE.md). Same share for a
# cut. Only for a change of all rates together: about 35 % for the 45 % bracket alone. People working
# less is not in it: that is counted in GROWTH_EFFECT_RANGES.
IR_BEHAVIOURAL_EROSION_SHARE: float = shared_value("comp.theta.ir")
# Flat tax on capital income: share of a rise lost because fewer dividends are paid out. A cut brings back
# half as much (Patrick, 2026-12-25): dividends reacted half as strongly to the 2018 cut as to the 2013
# rise (elasticities 2.1 and 4.2, docs/INCOME_TAX_RESPONSE.md).
PFU_BEHAVIOURAL_EROSION_SHARE: float = shared_value("comp.theta.pfu")
PFU_CUT_ASYMMETRY: float = shared_value("comp.pfu.asym_baisse")
# VAT and CSG, wherever they appear (levers, financing of tax cuts, Chile transition).
# VAT: share of the yield lost to extra fraud (read from budget_fr_sim_test), and share paid
# back from the next year because pensions and benefits follow prices (IPP 2025, table A2.3).
# CSG (rule of 2026-12-24): total response 0.034 (Neisser 2021, at the rate after the rise) minus
# 0.031 of lost work, already counted in GROWTH_EFFECT_RANGES. Same rule as income tax above. It was
# 0.012 until 2026-12-25, when the growth effect started counting the full point a worker loses.
VAT_LEAKAGE_SHARE: float = shared_value("comp.theta.tva")
CSG_AVOIDANCE_SHARE: float = 0.003
VAT_INDEXATION_CLAWBACK_SHARE: float = shared_value("comp.offset.tva_indexation")
# Corporate tax: profits moved abroad (macro/profit_shifting.py), read from budget_fr_sim_test.
IS_RATE_TODAY_PCT: float = shared_value("comp.tau0.is")
PROFIT_SHIFTING_SHARE_AT_TODAY_RATE: float = shared_value("comp.theta.is")
PROFIT_RETURN_ASYMMETRY: float = shared_value("comp.is.asym_baisse")
# Corporate tax: years before its effect on GDP starts, and before it is complete (Patrick, 2026-12-24)
CORPORATE_START_DELAY_YEARS: float = shared_value("offre.t0.is")
CORPORATE_BUILD_UP_YEARS: float = shared_value("offre.lag.is")
REFERENCE_LEGAL_AGE: float = 64.0  # the legal age the lever starts from
# Share of the gains in life expectancy at 60 added to the legal age in every reform, unless
# switched off (macro/age_indexation.py). A policy choice, not an estimate.
AGE_INDEX_STANDARD_SHARE: float = 2.0 / 3.0
AGE_EROSION_SHARE: float = shared_value("comp.offset.age_legal")
# A cut in a taxable benefit also lowers income tax and CSG and raises means-tested benefits.
# Share of the gross saving lost that way (decision 2026-12-24, IPP Note 129, figure 1):
BENEFIT_TAX_RETURN_SHARE: float = 0.21  # all pensions 21.3 %; also applied to an ARE cut
HIGH_PENSION_TAX_RETURN_SHARE: float = 0.32  # pensions above 3,000 EUR a month: 31.6 %

# ---------------------------------------------------------------------------------------------
# 5. Long-run effects of the reforms on GDP (macro/growth_effects.py, docs/GROWTH_EFFECTS.md)
# ---------------------------------------------------------------------------------------------
# Housing: extra homes started each year at full intensity, all in tight markets, on top of about
# 320,000 a year today (SDES, 12 months to October 2026). Decision of 2026-12-24.
HOUSING_FULL_INTENSITY_STARTS_PER_YEAR: int = 100_000

# Low / central / high size of each effect, in % of GDP per unit of the lever, once in full effect.
# A cut and a rise of the same tax have the same size and opposite signs. shared_growth_effect(...):
# read from budget_fr_sim_test. The others: see the entries below. The corporate-tax value there comes
# from this repository's evidence review (docs/CORPORATE_TAX_EFFECT.md).
GROWTH_EFFECT_RANGES: dict[str, tuple[float, float, float]] = {
    "cotis_patronales_delta": shared_growth_effect("cotis_patronales", digits=2),  # per point
    "csg_activite_delta": shared_growth_effect("csg", digits=2),  # per point, all bases
    "tva_normal": shared_growth_effect("tva_normal", digits=2),  # per point of the standard rate
    "ir_bareme_delta": shared_growth_effect("ir", digits=3),  # per % of the income-tax schedule
    "is_impots_prod": shared_growth_effect("is", digits=2),  # per point (2.6 Md EUR)
    # per % of generosity
    "travail_assurance_chomage": shared_growth_effect("travail_assurance_chomage", digits=3),
    "age_legal": shared_growth_effect("age_legal", digits=2),  # per year
    # Bozio-Wasmer (2024) central scenario, close to this design: "+9 460" FTE ("une neutralite en
    # emploi", ~+0.03 % of GDP) plus 2.7-5.5 Md EUR of extra wage bill from productivity, of
    # "ampleur incertaine" (at most ~0.1-0.2 % of GDP). 0.10 credits the first fully, the second in
    # part (decision 2026-12-22).
    "smic_rgdu_slope": (0.03, 0.10, 0.20),  # full intensity
    "logement_offre_plu": (0.05, 0.08, 0.60),  # full intensity: +100,000 starts a year
    "energie_deregulation": (0.0, 0.10, 0.30),  # full intensity
    "immigration_selection": (0.0, 0.20, 0.45),  # full intensity
    # Approved by Patrick on 2026-12-28 (docs/GROWTH_REFORMS_REVIEW.md); size reached in 2040
    "services_concurrence": (0.2, 0.5, 1.3),  # full intensity
    "emploi_jeunes": (0.0, 0.4, 1.0),  # full intensity
}
# Work of the under-25s: jobs build up steadily until 2040, the year for which the effect was set
YOUTH_BUILD_UP_YEARS: float = 14.0
# Output and pay of a young person's new job relative to the average job [assumption]. A full-year job pays more than
# the 0.41 that Insee finds for all who work before 25, many of them for part of the year
YOUTH_JOB_OUTPUT: float = 0.5
# Public cost of the measures at full intensity, billions of 2026 euros a year: about 250,000 net jobs (0.4 % of GDP
# at half the average output) at 28,000 EUR each. Between about 23,000 (guarantee scheme:
# 1.26 bn for 290,000 entries, 17 to 21 points more in work) and 31,000 to 47,000 (apprentices: 16 to
# 24 bn for 1.02 million, half of whom replace other jobs). Our calculation (Haut-commissariat, 2026; OFCE, 2024)
YOUTH_COST_MD: float = 7.0
# Jobs that depend on the cost of labour, in % of GDP per unit: a higher tax on wages raises lasting
# unemployment (Bassanini and Duval 2006: 0.28 point per point of tax wedge). This comes on top of
# the effects above, which are about hours worked. Decided by Patrick for budget_fr_sim_test on
# 2026-12-23. VAT: high case only. Unemployment insurance and the legal age are already jobs effects.
JOBS_EFFECT_RANGES: dict[str, tuple[float, float, float]] = {
    "cotis_patronales_delta": shared_growth_effect("cotis_patronales", digits=2, part="emploi"),
    "csg_activite_delta": shared_growth_effect("csg", digits=2, part="emploi"),
    "tva_normal": shared_growth_effect("tva_normal", digits=2, part="emploi"),
    "ir_bareme_delta": shared_growth_effect("ir", digits=3, part="emploi"),
}
# Unemployment benefits saved when these jobs raise GDP by 1 %, in % of GDP. One point of unemployment
# less saves 37.2 bn / 8.2 of benefits, net of the tax they pay, and adds 0.85 / (1 - 8.2 %) % of GDP.
UNEMPLOYMENT_BENEFITS_PER_GDP_PCT: float = (
    100.0
    * (shared_value("base.unedic.allocations") / shared_value("base.pib.2025"))
    / shared_value("base.chomage")
    * (1.0 - BENEFIT_TAX_RETURN_SHARE)
    / (shared_value("emploi.productivite_retour") / (1.0 - shared_value("base.chomage") / 100.0))
)

# Read by macro/risk_premium.py (central slope and estimation range): single source.
RISK_PREMIUM_DEFAULT_SLOPE_BP: float = shared_value("dette.beta")
# Share of the frontier AI productivity gain that France captures (macro/ai_productivity.py):
# starting value, cap, and weight of each reform lever in the lift between the two. The starting value
# is read from budget_fr_sim_test (Patrick, 2026-12-25: 0.72, OECD ratio of France's gains to the US's). No
# source identifies the cap or the weights: evidence and limits in docs/AI_CAPTURE.md.
AI_CAPTURE_STATUS_QUO: float = shared_value("ia.captation")
AI_CAPTURE_CEILING: float = 0.85
AI_CAPTURE_WEIGHT_DEREG: float = 0.50
# Unemployment insurance's 0.175 moved to EPL (Patrick, 2026-12-23): no evidence links benefit
# generosity to AI adoption, while EPL has the best evidence of the three. The sum is unchanged.
AI_CAPTURE_WEIGHT_ARE: float = 0.0
AI_CAPTURE_WEIGHT_EPL: float = 0.325
# RGDU redesign: excluded by the simulator since 2026-12-22, kept for sensitivity runs only.
AI_CAPTURE_WEIGHT_RGDU_EXCLUDED: float = 0.175
EMPIRICAL_DEBT_RANGE_MAX_PCT: float = 200.0
# Highest share of total land rent the incremental LVT may target. 0.92 (the previous silent
# clamp, now reported as a shortfall): at 0.92 the incremental rate is already ~40 % of land
# value a year; at 0.995 the closed form would allow ~700 % a year (review finding, 2026-12-19).
LVT_MAX_RENT_ABSORPTION_SHARE: float = 0.92
# Household table, long-run view: share of an employer-contribution cut (incl. minimum-wage
# relief) that reaches workers as higher gross wages, and the share of a gross wage rise that
# reaches net pay (after employee contributions, CSG and CRDS; before income tax).
# Household table: share of net VAT revenue paid by households (the rest: government 14.1 %,
# businesses 19.4 %, associations 1.5 %). DG Tresor, "Analyse de la composition des recettes
# de TVA" (Sept. 2025), 2022 data.
VAT_HOUSEHOLD_SHARE: float = 0.651
# The budget yield per point is net of the VAT paid by public bodies, so the household share of
# that yield is 0.651 / (1 - 0.141) = 75.8 % (tax_benefit/household_vat.py).
VAT_PUBLIC_BODIES_SHARE: float = 0.141
EMPLOYER_SSC_WAGE_PASS_THROUGH: float = 0.5
# Values a reader can pick for the household table's long-run view (decision 2026-12-21:
# central 50 %, with 25 % and 75 % shown as options).
EMPLOYER_SSC_WAGE_PASS_THROUGH_OPTIONS: tuple[float, ...] = (0.25, 0.5, 0.75)
# Property wealth for IFI, derived from each household's land value and rental income with
# policyengine-fr's own population ratios (population/archetypes.py): land = 0.55 x main
# residence + 0.58 x other property; rents = 3.6 % x other property. This ranks households by
# property; the taxable base is then calibrated by bracket to DGFiP IFI 2024 (bridge).
IFI_LAND_SHARE_MAIN_RESIDENCE: float = 0.55
IFI_LAND_SHARE_OTHER_PROPERTY: float = 0.58
IFI_RENTAL_GROSS_YIELD: float = 0.036
IFI_YIELD_TARGET_MEUR: float = 2_159.0  # DGFiP Statistiques n°33, IFI 2024
# Capital income (policyengine-fr's PFU base): declared total and the top 0.1 %'s share,
# decision 2026-12-27 (sources in the catalogue entries; other shares in published_tables).
CAPITAL_INCOME_TOTAL_MEUR: float = 68_000.0
CAPITAL_INCOME_SHARE_TOP_0_1: float = 0.50
# Share of all wages (self-employed income included, as in the panel) received by the top 0.1 %
# of earners: Insee, France portrait social 2025, figure 5 (2022, all employees).
WAGE_SHARE_TOP_0_1: float = 0.019
# Gross pay per euro of declared pay (declared = after contributions and deductible CSG). DGFiP's
# total is the declared one; policyengine-fr takes gross pay. Measured with policyengine-fr.
GROSS_PER_DECLARED_WAGE: float = 1.215
# Household net wealth split between real estate and financial/business assets (Insee HVP 2021
# & Garbinti-Goupille-Lebret-Piketty 2021): for owners, real-estate share declines smoothly
# with net wealth W as s_top + (s_mid - s_top) / (1 + W / W_half), keeping both real-estate
# and financial wealth strictly increasing in W.
REAL_ESTATE_SHARE_MIDDLE: float = 0.75
REAL_ESTATE_SHARE_TOP_ASYMPTOTE: float = 0.20
REAL_ESTATE_SHARE_HALF_WEALTH_EUR: float = 3_000_000.0
NET_WAGE_SHARE_OF_GROSS: float = 0.78


_JOBS_SOURCE = (
    "Bassanini et Duval (OCDE, 2006) : 0,28 point de chômage durable par point de coin fiscal. Bornes "
    "(moitié et double) et productivité de ces emplois (85 % de la moyenne) : choix de "
    "budget_fr_sim_test, sans source directe"
)
PARAMETER_CATALOGUE: tuple[ParameterEntry, ...] = (
    ParameterEntry(
        id="tva_normal_yield",
        category="static_yield",
        label="Rendement TVA taux normal",
        value=YIELD_TVA_NORMAL_MD_PER_PT,
        unit="Md€/pt",
        epistemic_status="sourced",
        bounds=(6.8, 8.2),
        source="DG Trésor / Cour des comptes ; budget_fr_sim_test rend.tva_normal",
        notes="Réconcilié depuis 5,6 Md€/pt vers 7,5 Md€/pt (cohérent avec tax_financing.py).",
    ),
    ParameterEntry(
        id="cotis_patronales_yield",
        category="static_yield",
        label="Rendement cotisations patronales (toutes assiettes)",
        value=YIELD_COTIS_PATRONALES_MD_PER_PT,
        unit="Md€/pt",
        epistemic_status="sourced",
        bounds=(6.8, 8.0),
        source="URSSAF / PLFSS 2026 ; budget_fr_sim_test rend.cotis",
        notes="Réconcilié depuis 7,8 Md€/pt vers 7,4 Md€/pt.",
    ),
    ParameterEntry(
        id="csg_all_bases_yield",
        category="static_yield",
        label="Rendement CSG toutes assiettes",
        value=YIELD_CSG_ALL_BASES_MD_PER_PT,
        unit="Md€/pt",
        epistemic_status="sourced",
        bounds=(15.5, 18.5),
        source="LFSS 2026 / DSS ; budget_fr_sim_test rend.csg",
        notes="Réconcilié depuis 11,2 Md€/pt (activité seule) vers 17,0 Md€/pt (toutes bases).",
    ),
    ParameterEntry(
        id="ir_bareme_yield",
        category="static_yield",
        label="Rendement variation proportionnelle du barème IR",
        value=YIELD_IR_BAREME_MD_PER_PCT,
        unit="Md€/%",
        epistemic_status="sourced",
        bounds=(0.90, 1.08),
        source="DGFiP PLF 2026 ; budget_fr_sim_test rend.ir",
        notes="Réconcilié depuis 0,95 Md€/% vers 1,0 Md€/% sur base ~100 Md€.",
    ),
    ParameterEntry(
        id="is_impots_prod_yield",
        category="static_yield",
        label="Rendement IS / impôts de production",
        value=YIELD_IS_IMPOTS_PROD_MD_PER_PT,
        unit="Md€/pt",
        epistemic_status="sourced",
        bounds=(2.3, 2.9),
        source="DGFiP / budget_fr_sim_test rend.is (sourcé calcul)",
        notes="Aligné sur l'assiette IS effective.",
    ),
    ParameterEntry(
        id="pfu_yield",
        category="static_yield",
        label="Rendement PFU / fiscalité du capital",
        value=YIELD_PFU_MD_PER_PT,
        unit="Md€/pt",
        epistemic_status="sourced",
        bounds=(0.35, 0.55),
        source="DGFiP / PLF assiette RCM",
        notes="Base brute avant érosion comportementale (0,35 sur hausse).",
    ),
    ParameterEntry(
        id="af_deplafonnement_cost",
        category="static_yield",
        label="Coût statutaire déplafonnement des AF",
        value=YIELD_AF_DEPLAFONNEMENT_MD,
        unit="Md€",
        epistemic_status="sourced",
        bounds=(0.8, 1.3),
        source="CNAF / Cour des comptes ; policyengine-fr make_af_deplafonnement_reform",
        notes="Coût de suppression du plafond de ressources sur les allocations familiales.",
    ),
    ParameterEntry(
        id="af_premier_enfant_cost",
        category="static_yield",
        label="Coût statutaire AF dès le 1er enfant (+0,16 BMAF)",
        value=YIELD_AF_PREMIER_ENFANT_REF_MD,
        unit="Md€",
        epistemic_status="sourced",
        bounds=(2.8, 3.8),
        source="CNAF / PLFSS ; policyengine-fr make_af_premier_enfant_reform",
        notes="Référence calibrée pour taux_premier_enfant = 0,16 BMAF.",
    ),
    ParameterEntry(
        id="ir_plafond_qf_cost",
        category="static_yield",
        label="Coût relèvement du plafond QF (+1x)",
        value=YIELD_IR_PLAFOND_QF_MD_PER_MULT,
        unit="Md€/mult",
        epistemic_status="sourced",
        bounds=(1.6, 2.3),
        source="DGFiP PLF Tome II ; policyengine-fr make_ir_plafond_qf_reform",
        notes="Coût par incrément de 1,0× du plafond par demi-part.",
    ),
    ParameterEntry(
        id="ir_abattement_pensions_yield",
        category="static_yield",
        label="Suppression de l'abattement de 10 % sur les pensions",
        value=PENSION_ALLOWANCE_REMOVAL_MD,
        unit="Md€",
        epistemic_status="sourced",
        bounds=(3.2, 4.1),
        source=(
            "DGFiP Voies et moyens Tome II (~4,96 Md€ 2025, ~5,3 Md€ 2026), moins 1,3 Md€ déjà dans "
            "la trajectoire sans réforme"
        ),
        notes=(
            "Le projet de budget 2027 plafonnait l'abattement à 3 000 € par foyer. La prévision de la "
            "Commission en tient compte : 1,2 à 1,4 Md€ par an, selon la presse. La loi adoptée "
            "retient 1 000 € : à revoir avec la prochaine prévision."
        ),
    ),
    ParameterEntry(
        id="are_yield",
        category="static_yield",
        label="Sensibilité financière ARE (% générosité)",
        value=YIELD_ARE_MD_PER_PCT,
        unit="Md€/%",
        epistemic_status="sourced",
        bounds=(0.30, 0.42),
        source="Unédic 2026 (masse ARE ~37 Md€)",
        notes="Montant brut ; le retour en impôts et en aides (21 %) est déduit à part.",
    ),
    ParameterEntry(
        id="smic_rgdu_slope_cost",
        category="static_yield",
        label="Coût statique refonte pente RGDU",
        value=COST_SMIC_RGDU_SLOPE_MD,
        unit="Md€",
        epistemic_status="assumption",
        bounds=(1.0, 3.2),
        source=(
            "Calcul interne (macro/rgdu_cost.py) : formule légale (CSS L241-13) sur la "
            "distribution Insee 2023 des salaires EQTP du privé, calée sur l'enveloppe "
            "officielle (~75 Md€) ; Bozio-Wasmer (2024) pour le taux au SMIC"
        ),
        notes=(
            "Coût à intensité 1 de la RGDU linéaire jusqu'à 2,5 SMIC (taux au SMIC -4,05 pts, "
            "sans plancher). Barème par intensité : 0,25 -> -0,4 ; 0,5 -> -0,2 ; 0,75 -> +0,6 ; "
            "1 -> +2,1 Md€. Fourchette : bas = 15 % des EQTP au SMIC exact (Dares, salaire de "
            "base), haut = D1 Insee +4,5 %. Remplace les 2,4 Md€ antérieurs, non documentés "
            "(la réforme précédente, exposant 1,0 jusqu'à 3 SMIC, aurait coûté ~32 Md€)."
        ),
    ),
    ParameterEntry(
        id="rgdu_relief_envelope",
        category="static_yield",
        label="Enveloppe des allègements généraux (droit 2026)",
        value=RGDU_RELIEF_ENVELOPE_MD,
        unit="Md€",
        epistemic_status="sourced",
        bounds=(73.0, 77.0),
        source="Groupe d'experts allègements, via vie-publique 295634 (75,4 Md€ en 2024) ; PLFSS",
        notes="Sert à caler le coût de la refonte RGDU sur le montant observé.",
    ),
    ParameterEntry(
        id="age_legal_hausse_yield",
        category="pensions",
        label="Économie retraite par année d'âge légale (+)",
        value=AGE_LEGAL_SAVINGS_MD_PER_YEAR_UP,
        unit="Md€/an",
        epistemic_status="sourced",
        bounds=(4.2, 5.8),
        source="COR 2026 / DG Trésor ; budget_fr_sim_test rend.age_legal.hausse",
        notes="Réconcilié depuis 9,5 Md€/an (qui correspondait à 2 ans) vers 4,95 Md€/an.",
    ),
    ParameterEntry(
        id="age_legal_baisse_cost",
        category="pensions",
        label="Coût retraite par année d'âge légale (-)",
        value=AGE_LEGAL_COST_MD_PER_YEAR_DOWN,
        unit="Md€/an",
        epistemic_status="sourced",
        bounds=(3.2, 4.6),
        source="COR 2026 ; budget_fr_sim_test rend.age_legal.baisse",
        notes="Asymétrie documentée en cas d'abaissement sous 64 ans.",
    ),
    ParameterEntry(
        id="age_index_share",
        category="pensions",
        label="Part des gains d'espérance de vie ajoutée à l'âge légal",
        value=AGE_INDEX_STANDARD_SHARE,
        unit="part du gain à 60 ans",
        epistemic_status="assumption",
        bounds=(0.0, 1.0),
        source=(
            "OCDE, Panorama des pensions 2025 : deux tiers en Finlande, aux Pays-Bas, au Portugal et en "
            "Suède ; la totalité au Danemark, en Estonie, en Grèce, en Italie et en Slovaquie. "
            "Espérance de vie : Insee, projections 2026, scénario central"
        ),
        notes=(
            "Choix de politique (décision du 29 décembre 2026), dans toutes les réformes, désactivable. "
            "S'applique après la génération 1969 ; l'âge ne baisse jamais. Voir docs/AGE_INDEXATION.md."
        ),
    ),
    ParameterEntry(
        id="pension_indexation_yield",
        category="pensions",
        label="Sous/sur-indexation uniforme des pensions",
        value=PENSION_INDEXATION_MD_PER_PP,
        unit="Md€/pp",
        epistemic_status="sourced",
        bounds=(3.8, 4.8),
        source="COR / DREES 2026 (1 pp sur ~435 Md€ de pensions totales)",
        notes=(
            "Réconcilié depuis 8,2 Md€/pp (cumul 2 ans) vers l'effet 1 pp plein régime. Montant "
            "brut ; le retour en impôts et en aides (21 %) est déduit à part."
        ),
    ),
    ParameterEntry(
        id="equinoxe_savings",
        category="pensions",
        label="Économies progressives Équinoxe 2025",
        value=EQUINOXE_SAVINGS_MD,
        unit="Md€",
        epistemic_status="assumption",
        bounds=(16.6, 20.5),
        source=(
            "Taux de CapiModel appliqués à la distribution des pensions de la DREES (Les retraités "
            "et les retraites, édition 2026, graphique 4a)"
        ),
        notes=(
            "Distribution lue sur le graphique (fin 2020) et portée à 2026. Le code de CapiModel "
            "donne aussi 16,7 à 17,7 Md€, selon le nombre de retraités. Les pensions de réversion "
            "ne sont pas comptées, et le graphique donne 7,2 % de pensions au-dessus de 3 000 €, "
            "contre 8 % dans le texte de la DREES : le vrai montant est peut-être plus élevé (18,1 à "
            "18,8 Md€ avec 7,5 à 8 %). Bas : sans la hausse de 2025-2026 ; haut : ancienne valeur "
            "(note de CapiModel, corrigée depuis). Montant brut "
            "(baisse des pensions versées) ; le retour en impôts (32 %) est déduit à part."
        ),
    ),
    ParameterEntry(
        id="benefit_tax_return_share",
        category="pensions",
        label="Économie sur une prestation perdue en impôts et en aides",
        value=BENEFIT_TAX_RETURN_SHARE,
        unit="part de l'économie",
        epistemic_status="sourced",
        bounds=(0.0, 0.30),
        source=(
            "IPP, Note n° 129 (sept. 2026), figure 1 : 21,3 % pour l'ensemble des retraités "
            "(valeur lue sur le graphique)"
        ),
        notes=(
            "Remplace 20 %. Un gel des pensions de base économise 6,6 Md€ bruts mais 5,2 Md€ nets (−21,2 %) : "
            "moins d'IR et de CSG, plus d'aides sous conditions de ressources. Appliqué à "
            "l'indexation des pensions, aux baisses automatiques du mode suédois et, par "
            "extension, à l'assurance chômage (policyengine-fr y mesure plutôt 35 %)."
        ),
    ),
    ParameterEntry(
        id="high_pension_tax_return_share",
        category="pensions",
        label="Économie sur les pensions élevées perdue en impôts",
        value=HIGH_PENSION_TAX_RETURN_SHARE,
        unit="part de l'économie",
        epistemic_status="sourced",
        bounds=(0.23, 0.45),
        source=(
            "IPP, Note n° 129 (sept. 2026), figure 1 : 31,6 % pour les retraités au-dessus de "
            "3 000 € par mois (valeur lue sur le graphique)"
        ),
        notes=(
            "La réforme Équinoxe 2025 prend l'essentiel sur les pensions de plus de 3 000 € par mois. "
            "Plus forte que le retour moyen (21 %), car ces pensions sont plus imposées. Remplace "
            "38 %, une estimation haute tirée du barème de l'impôt ; l'IPP part des pensions "
            "réelles (26 % au-dessus de 2 000 € par mois)."
        ),
    ),
    ParameterEntry(
        id="sweden_transition_cost_factor",
        category="pensions",
        label="Facteur de coût de transition Suède NDC+PPM",
        value=SWEDEN_COST_FACTOR,
        unit="part cotis. détournées",
        epistemic_status="assumption",
        bounds=(0.25, 0.70),
        source="macro/pensions.py (paramètre réduit non sourcé CapiModel)",
        notes="Signalé comme hypothèse en attente d'un calage détaillé sur la branche Suède.",
    ),
    ParameterEntry(
        id="ir_behavioural_erosion",
        category="behavioural",
        label="Impôt sur le revenu : part du rendement qui échappe à l'impôt",
        value=IR_BEHAVIOURAL_EROSION_SHARE,
        unit="part du flux",
        epistemic_status="sourced",
        bounds=(0.03, 0.20),
        source=(
            "budget_fr_sim_test comp.theta.ir (décision de Patrick, 24 décembre 2026) ; étude dans "
            "docs/INCOME_TAX_RESPONSE.md"
        ),
        notes=(
            "Net des 20 % récupérés sur d'autres impôts. Même part pour une hausse et une baisse, "
            "quand tous les taux varient ensemble ; pour la seule tranche à 45 %, environ 35 %. Le "
            "travail en moins est compté à part, dans les effets sur le PIB. Aucun paquet publié "
            "n'utilise ce levier."
        ),
    ),
    ParameterEntry(
        id="vat_indexation_clawback",
        category="behavioural",
        label="Rendement de la TVA reversé par l'indexation des pensions et prestations",
        value=VAT_INDEXATION_CLAWBACK_SHARE,
        unit="part du rendement",
        epistemic_status="sourced",
        bounds=(0.15, 0.25),
        source=(
            "IPP, « Effets budgétaires et redistributifs des mesures socio-fiscales » (juin 2025), "
            "tableaux 2.1 et A2.3"
        ),
        notes=(
            "Une hausse de TVA augmente les prix, donc les pensions et prestations indexées, avec "
            "un an de retard. IPP, pour un point sur tous les taux : 2,3 Md€ sur 10,8 Md€ nets de "
            "la TVA payée par les administrations (21 %) si 80 % de la hausse passe dans les prix, "
            "25 % si elle y passe en entier. Nos calculs à partir de ces tableaux : 18 à 22 % pour "
            "le seul taux normal, et environ 16 % si 60 % de la hausse passe dans les prix. Le "
            "rendement de 7,5 Md€ par point (DG Trésor) est lui aussi net de la TVA payée par les "
            "administrations."
        ),
    ),
    ParameterEntry(
        id="vat_leakage",
        category="behavioural",
        label="Rendement de la TVA perdu en fraude",
        value=VAT_LEAKAGE_SHARE,
        unit="part du rendement",
        epistemic_status="sourced",
        bounds=(0.0, 0.08),
        source=(
            "Commission européenne (DG TAXUD), VAT Gap in the EU 2025 ; budget_fr_sim_test "
            "comp.theta.tva"
        ),
        notes=(
            "Fraude supplémentaire due à la hausse du taux. L'écart de TVA total est de 5,6 % en "
            "2023."
        ),
    ),
    ParameterEntry(
        id="csg_avoidance",
        category="behavioural",
        label="Rendement de la CSG perdu en optimisation fiscale",
        value=CSG_AVOIDANCE_SHARE,
        unit="part du rendement",
        epistemic_status="sourced",
        bounds=(0.0, 0.03),
        source="Neisser (2021), tableau 8 ; budget_fr_sim_test comp.theta.csg (part non réelle)",
        notes=(
            "Réponse totale 0,034, moins 0,031 de travail en moins (compté dans les effets sur le "
            "PIB) : 0,003. Remplace 0,012 depuis le 2026-12-25, car l'effet sur le PIB est plus "
            "fort. Bornes : 0 si toute la réponse vient du travail, environ 0,03 si aucune part "
            "n'en vient. "
            "Avec le coût de croissance haut (bande prudente, scénario très pessimiste), le calcul "
            "donnerait 0 : la perte y est donc un peu surestimée."
        ),
    ),
    ParameterEntry(
        id="profit_shifting",
        category="behavioural",
        label="Hausse de l'IS perdue en bénéfices déplacés à l'étranger",
        value=PROFIT_SHIFTING_SHARE_AT_TODAY_RATE,
        unit="part du rendement, au taux actuel de 25 %",
        epistemic_status="sourced",
        bounds=(0.15, 0.30),
        source="budget_fr_sim_test comp.theta.is (Beer, de Mooij et Liu 2020 ; Aliprandi et al. 2025)",
        notes=(
            "La part suit le nouveau taux : 24 % quand il passe à 30 %. Les grandes entreprises et les ETI paient environ 56 % "
            "de l'IS. S'ajoute à l'effet sur le PIB, qui ne compte que l'investissement."
        ),
    ),
    ParameterEntry(
        id="profit_return",
        category="behavioural",
        label="Bénéfices ramenés en France par une baisse de l'IS",
        value=PROFIT_RETURN_ASYMMETRY,
        unit="part de ce qu'une hausse ferait partir",
        epistemic_status="assumption",
        bounds=(0.0, 1.0),
        source="budget_fr_sim_test comp.is.asym_baisse (choix de Patrick, 7 décembre 2026)",
        notes=(
            "Aucune étude ne sépare hausses et baisses. Vaut 0 dans le scénario très pessimiste : "
            "aucun bénéfice ne revient."
        ),
    ),
    ParameterEntry(
        id="corporate_build_up",
        category="macro",
        label="IS : années avant le plein effet sur le PIB",
        value=CORPORATE_BUILD_UP_YEARS,
        unit="ans",
        epistemic_status="sourced",
        bounds=(7.0, 20.0),
        source="budget_fr_sim_test offre.lag.is (décision de Patrick, 24 décembre 2026 : 15 à 20 ans)",
        notes=(
            "Donne 60 % de l'effet après 10 ans, comme Mésange (62 %). L'effet commence un an après "
            "la réforme. Les autres réformes atteignent leur plein effet en 8 ans."
        ),
    ),
    ParameterEntry(
        id="pfu_behavioural_erosion",
        category="behavioural",
        label="Érosion comportementale à la hausse sur le PFU",
        value=PFU_BEHAVIOURAL_EROSION_SHARE,
        unit="part du flux",
        epistemic_status="sourced",
        bounds=(0.20, 0.50),
        source="DG Trésor / Bach et al. (2019) évaluation PFU",
        notes="Part d'une hausse perdue parce que moins de dividendes sont versés. Pour une baisse : voir la ligne suivante.",
    ),
    ParameterEntry(
        id="pfu_cut_return",
        category="behavioural",
        label="Dividendes versés en plus après une baisse du PFU",
        value=PFU_CUT_ASYMMETRY,
        unit="part de ce qu'une hausse ferait perdre",
        epistemic_status="sourced",
        bounds=shared_range("comp.pfu.asym_baisse"),
        source=(
            "budget_fr_sim_test comp.pfu.asym_baisse (décision de Patrick, 25 décembre 2026) : les dividendes ont réagi "
            "deux fois moins à la baisse de 2018 qu'à la hausse de 2013 (élasticités de 2,1 et 4,2)"
        ),
        notes=(
            "Une baisse coûte donc 17,5 % de moins que son montant brut. Vaut 0 dans le scénario très pessimiste. "
            "Aucun paquet publié n'utilise ce levier."
        ),
    ),
    ParameterEntry(
        id="age_erosion_share",
        category="behavioural",
        label="Déport chômage/invalidité sur le recul d'âge",
        value=AGE_EROSION_SHARE,
        unit="part des économies",
        epistemic_status="sourced",
        bounds=(0.15, 0.25),
        source="COR / DARES ; budget_fr_sim_test comp.offset.age_legal",
        notes="Ampute de 20 % les économies brutes de recul de l'âge légal.",
    ),
    ParameterEntry(
        id="tier3_admin_savings_unit",
        category="tier3",
        label="Économie administrative T3 par unité (#20)",
        value=TIER3_ADMIN_SAVINGS_MD_PER_UNIT,
        unit="Md€/unité",
        epistemic_status="assumption",
        bounds=(2.0, 5.0),
        source="Hypothèse normative (absence de modèle micro-administratif)",
        notes="Comptée à 50 % dans le scénario très pessimiste, à 0 % dans sa variante sans économies.",
    ),
    ParameterEntry(
        id="tier3_ondam_pp",
        category="tier3",
        label="Dépenses de santé : 1 % de moins que la trajectoire (#21)",
        value=TIER3_ONDAM_MD_PER_PP,
        unit="Md€ par %",
        epistemic_status="assumption",
        bounds=(2.65 * SHARED_YIELD_TO_2026, TIER3_ONDAM_MD_PER_PP),
        source=(
            "1 % des dépenses publiques de santé : 267,6 Md€ en 2025 (Insee), lu dans le fichier "
            "partagé du simulateur budgétaire ; bas : 1 % de l'ONDAM (environ 265 Md€)"
        ),
        notes="Remplace 6,0, plus du double de 1 % de la dépense, que la source citée ne justifiait pas. Que l'économie soit"
        " réalisable reste une hypothèse. Comptée à 50 % dans le scénario très pessimiste, à 0 % dans sa variante sans économies.",
    ),
    ParameterEntry(
        id="tier3_regalien_ed_unit",
        category="tier3",
        label="Réallocation régalien / éducation T3 (#22)",
        value=TIER3_REGALIEN_ED_MD_PER_UNIT,
        unit="Md€/unité",
        epistemic_status="assumption",
        bounds=(1.5, 4.5),
        source="Hypothèse normative de redéploiement budgétaire",
        notes="Les économies (pas les dépenses nouvelles) sont réduites de moitié dans le scénario très pessimiste.",
    ),
    ParameterEntry(
        id="floor_tier3_haircut",
        category="epistemic_bands",
        label="Part des économies supposées réalisée dans le scénario très pessimiste",
        value=FLOOR_TIER3_HAIRCUT,
        unit="part réalisée",
        epistemic_status="assumption",
        bounds=(0.0, 1.0),
        source="Convention (revue France 2040, point 6)",
        notes="Une variante sans aucune économie est affichée à côté.",
    ),
    ParameterEntry(
        id="growth_cotis",
        category="growth",
        label="Effet sur le PIB : cotisations patronales",
        value=GROWTH_EFFECT_RANGES["cotis_patronales_delta"][1],
        unit="% du PIB par point",
        epistemic_status="sourced",
        bounds=GROWTH_EFFECT_RANGES["cotis_patronales_delta"][::2],
        source=(
            "budget_fr_sim_test, docs/sigma-fiscal.md : élasticité de l'offre de travail 0,25 "
            "(0,15 à 0,40), Elminejad et al. (2023)"
        ),
        notes=(
            "Une baisse élève le PIB, une hausse l'abaisse d'autant. Remplace 0,22, non documenté."
        ),
    ),
    ParameterEntry(
        id="growth_csg",
        category="growth",
        label="Effet sur le PIB : CSG",
        value=GROWTH_EFFECT_RANGES["csg_activite_delta"][1],
        unit="% du PIB par point",
        epistemic_status="sourced",
        bounds=GROWTH_EFFECT_RANGES["csg_activite_delta"][::2],
        source=(
            "budget_fr_sim_test, docs/sigma-fiscal.md : élasticité de l'offre de travail 0,25 "
            "(0,15 à 0,40), Elminejad et al. (2023)"
        ),
        notes=(
            "Une hausse abaisse le PIB, y compris quand la CSG finance une baisse d'impôt. "
            "Remplace 0,24 depuis le 2026-12-25 : un salarié perd tout le point de CSG sur son "
            "salaire, même si 30 % de la recette vient des retraités et du capital."
        ),
    ),
    ParameterEntry(
        id="growth_vat",
        category="growth",
        label="Effet sur le PIB : TVA, taux normal",
        value=GROWTH_EFFECT_RANGES["tva_normal"][1],
        unit="% du PIB par point",
        epistemic_status="sourced",
        bounds=GROWTH_EFFECT_RANGES["tva_normal"][::2],
        source=(
            "budget_fr_sim_test, docs/sigma-fiscal.md : élasticité de l'offre de travail 0,25 "
            "(0,15 à 0,40), Elminejad et al. (2023)"
        ),
        notes=(
            "Une hausse abaisse le PIB. Compté depuis le 2026-12-23, y compris quand la TVA "
            "finance une baisse d'impôt."
        ),
    ),
    ParameterEntry(
        id="growth_ir",
        category="growth",
        label="Effet sur le PIB : barème de l'impôt sur le revenu",
        value=GROWTH_EFFECT_RANGES["ir_bareme_delta"][1],
        unit="% du PIB par % du barème",
        epistemic_status="sourced",
        bounds=GROWTH_EFFECT_RANGES["ir_bareme_delta"][::2],
        source=(
            "budget_fr_sim_test, offre.ir.* : réactions par tranche, Lehmann et al. (2013), "
            "Cabannes et al. (2014), Neisser (2021)"
        ),
        notes=("Une hausse abaisse le PIB. Aucun paquet publié n'utilise ce levier."),
    ),
    ParameterEntry(
        id="growth_corporate",
        category="growth",
        label="Effet sur le PIB : impôt sur les sociétés et de production",
        value=GROWTH_EFFECT_RANGES["is_impots_prod"][1],
        unit="% du PIB par point (2,6 Md€)",
        epistemic_status="sourced",
        bounds=GROWTH_EFFECT_RANGES["is_impots_prod"][::2],
        source=("Revue des études, docs/CORPORATE_TAX_EFFECT.md : 0,10, fourchette 0,04 à 0,20"),
        notes=(
            "Remplace 0,20. Une hausse coûte autant qu'une baisse rapporte. L'Atlas montre les "
            "trois valeurs. Pour les seuls impôts de production, la fourchette de la revue va de "
            "0,02 à 0,19."
        ),
    ),
    ParameterEntry(
        id="jobs_cotis",
        category="jobs",
        label="Effet sur le PIB par l'emploi : cotisations patronales",
        value=JOBS_EFFECT_RANGES["cotis_patronales_delta"][1],
        unit="% du PIB par point",
        epistemic_status="sourced",
        bounds=JOBS_EFFECT_RANGES["cotis_patronales_delta"][::2],
        source=_JOBS_SOURCE,
        notes=(
            "S'ajoute à l'effet sur les heures travaillées. Une hausse détruit autant d'emplois "
            "qu'une baisse en crée. Chaque emploi créé fait aussi économiser des allocations chômage."
        ),
    ),
    ParameterEntry(
        id="jobs_csg",
        category="jobs",
        label="Effet sur le PIB par l'emploi : CSG",
        value=JOBS_EFFECT_RANGES["csg_activite_delta"][1],
        unit="% du PIB par point",
        epistemic_status="sourced",
        bounds=JOBS_EFFECT_RANGES["csg_activite_delta"][::2],
        source=_JOBS_SOURCE,
        notes=(
            "S'ajoute à l'effet sur les heures travaillées, y compris quand la CSG finance une "
            "baisse d'impôt ou la transition des retraites."
        ),
    ),
    ParameterEntry(
        id="jobs_vat",
        category="jobs",
        label="Effet sur le PIB par l'emploi : TVA, taux normal",
        value=JOBS_EFFECT_RANGES["tva_normal"][1],
        unit="% du PIB par point",
        epistemic_status="assumption",
        bounds=JOBS_EFFECT_RANGES["tva_normal"][::2],
        source=_JOBS_SOURCE,
        notes=(
            "Nul au centre : la mesure de l'OCDE exclut les impôts sur la consommation. Le haut "
            "suppose que 30 % de la hausse pèse sur les revenus du travail."
        ),
    ),
    ParameterEntry(
        id="jobs_ir",
        category="jobs",
        label="Effet sur le PIB par l'emploi : barème de l'impôt sur le revenu",
        value=JOBS_EFFECT_RANGES["ir_bareme_delta"][1],
        unit="% du PIB par % du barème",
        epistemic_status="sourced",
        bounds=JOBS_EFFECT_RANGES["ir_bareme_delta"][::2],
        source=_JOBS_SOURCE,
        notes=(
            "S'ajoute à l'effet sur les heures travaillées. Aucun paquet publié n'utilise ce levier."
        ),
    ),
    ParameterEntry(
        id="growth_unemployment",
        category="growth",
        label="Effet sur le PIB : assurance chômage",
        value=GROWTH_EFFECT_RANGES["travail_assurance_chomage"][1],
        unit="% du PIB par % de générosité",
        epistemic_status="sourced",
        bounds=GROWTH_EFFECT_RANGES["travail_assurance_chomage"][::2],
        source=(
            "Banque de France, Bulletin 264/1 (2026), réforme de 2023 : −0,4 point de chômage "
            "structurel ; conversion budget_fr_sim_test"
        ),
        notes=("Une indemnisation moins généreuse élève l'emploi, donc le PIB. Remplace 0,03."),
    ),
    ParameterEntry(
        id="growth_legal_age",
        category="growth",
        label="Effet sur le PIB : âge légal",
        value=GROWTH_EFFECT_RANGES["age_legal"][1],
        unit="% du PIB par année",
        epistemic_status="sourced",
        bounds=GROWTH_EFFECT_RANGES["age_legal"][::2],
        source=(
            "DG Trésor, simulations pour le COR (mars 2026), 64 → 65 ans : +0,5 % à 5 ans, +0,6 %"
            " à 10 ans, +0,7 % à 18 ans"
        ),
        notes=("Remplace 0,38. Un abaissement de l'âge coûte autant qu'un relèvement rapporte."),
    ),
    ParameterEntry(
        id="rgdu_supply_gdp_effect",
        category="growth",
        label="Effet d'offre durable de la refonte RGDU (intensité 1)",
        value=GROWTH_EFFECT_RANGES["smic_rgdu_slope"][1],
        unit="% du PIB",
        epistemic_status="assumption",
        bounds=GROWTH_EFFECT_RANGES["smic_rgdu_slope"][::2],
        source=(
            "Bozio-Wasmer (2024), scénario central (−4,05 pts au SMIC, sortie ~2,5 SMIC) : "
            "« +9 460 » ETP, « une neutralité en emploi » ; masse salariale +2,7 à 5,5 Md€ "
            "« grâce aux augmentations de productivité », d'« ampleur incertaine »"
        ),
        notes=(
            "Bas : effet emploi seul (~0,03 %). Haut : gains de productivité entièrement crédités "
            "(~0,2 %). Proportionnel à l'intensité (approximation : aux intensités basses, la "
            "baisse au SMIC précède les gains au milieu de l'échelle). Le levier n'alimente plus "
            "la réallocation du panel ni la captation des gains de l'IA (mécanisme "
            "plausible mais non chiffré, Bozio-Wasmer p. 111 ; gain de productivité déjà compté "
            "ici). Remplace 0,35 % fixé pour la refonte précédente (~32 Md€)."
        ),
    ),
    ParameterEntry(
        id="growth_housing",
        category="growth",
        label="Effet sur le PIB : 100 000 logements de plus par an (intensité 1)",
        value=GROWTH_EFFECT_RANGES["logement_offre_plu"][1],
        unit="% du PIB",
        epistemic_status="assumption",
        bounds=GROWTH_EFFECT_RANGES["logement_offre_plu"][::2],
        source=(
            "Calcul de budget_fr_sim_test à partir de Combes et al. (2012) : des actifs "
            "s'installent près de meilleurs emplois. Repère : Greaney (2026)"
        ),
        notes=(
            "100 000 logements commencés de plus par an, en zone tendue, contre environ 320 000 "
            "aujourd'hui. La part des logements occupés par des actifs venus d'ailleurs (25 à "
            "75 %) est supposée. Le calcul donne 0,05 / 0,19 / 0,60 ; la valeur centrale est "
            "abaissée à 0,08, car il omet les coûts de congestion et dépasse le repère "
            "américain. Non compté : les loyers des nouveaux logements, qui augmenteraient le PIB "
            "mais presque pas les recettes. Remplace 0,40 (transposé du Royaume-Uni, sans équivalent "
            "en logements pour la France)."
        ),
    ),
    ParameterEntry(
        id="growth_energy",
        category="growth",
        label="Effet sur le PIB : énergie et permis industriels, hors IA (intensité 1)",
        value=GROWTH_EFFECT_RANGES["energie_deregulation"][1],
        unit="% du PIB",
        epistemic_status="assumption",
        bounds=GROWTH_EFFECT_RANGES["energie_deregulation"][::2],
        source=(
            "Aucune étude ne chiffre cette réforme. Repères : La Fabrique de l'industrie (2023), "
            "une électricité 10 % moins chère vaut environ 0,01 % du PIB pour l'industrie ; FMI, "
            "WP/25/104"
        ),
        notes=(
            "Valeur choisie par le modèle (décision du 24 décembre 2026). Remplace 0,45, dont la source citée (FMI,"
            " WP/25/67) porte sur l'IA, comptée à part. Avec le logement, le total central "
            "(0,18 %) reste sous le maximum du FMI (0,7 %)."
        ),
    ),
    ParameterEntry(
        id="growth_competition",
        category="growth",
        label="Effet sur le PIB : concurrence dans les services (intensité 1)",
        value=GROWTH_EFFECT_RANGES["services_concurrence"][1],
        unit="% du PIB",
        epistemic_status="assumption",
        bounds=GROWTH_EFFECT_RANGES["services_concurrence"][::2],
        source=(
            "OCDE, étude économique de la France (juin 2026), tableau 1.7 : +0,5 % après dix ans si les "
            "barrières dans les services passent à la moyenne de l'OCDE. Bas : professions du droit seules (OCDE, "
            "2015). Haut : France Stratégie (2019)"
        ),
        notes=(
            "Professions réglementées et commerce. L'OCDE suppose une application complète et rapide. Une étude de la "
            "BCE ne trouve pas d'effet direct sur la productivité. Décision du 28 décembre 2026 "
            "(docs/GROWTH_REFORMS_REVIEW.md)."
        ),
    ),
    ParameterEntry(
        id="growth_youth_jobs",
        category="growth",
        label="Effet sur le PIB en 2040 : emploi des moins de 25 ans (intensité 1)",
        value=GROWTH_EFFECT_RANGES["emploi_jeunes"][1],
        unit="% du PIB",
        epistemic_status="assumption",
        bounds=GROWTH_EFFECT_RANGES["emploi_jeunes"][::2],
        source=(
            "OCDE, étude économique de la France (juin 2026), tableau 1.7 : +0,8 % après dix ans si l'emploi des "
            "15-24 ans atteint la moyenne de l'OCDE en 2050. Haut : ce chemin, en 2040. Centre : moins de la moitié"
        ),
        notes=(
            "Aucune mesure connue n'a comblé cet écart : la valeur centrale est un jugement et la valeur basse est "
            "zéro. Décision du 28 décembre 2026 (docs/GROWTH_REFORMS_REVIEW.md)."
        ),
    ),
    ParameterEntry(
        id="youth_jobs_cost",
        category="tier3",
        label="Coût public des mesures pour l'emploi des jeunes (intensité 1)",
        value=YOUTH_COST_MD,
        unit="Md€ 2026 par an",
        epistemic_status="assumption",
        bounds=(5.0, 11.0),
        source=(
            "Notre calcul : environ 250 000 emplois nets à 28 000 € chacun. Repères : contrat d'engagement jeune et "
            "apprentissage (Haut-commissariat, décembre 2026 ; OFCE, 2024)"
        ),
        notes="Payé même si les emplois ne viennent pas (fourchette prudente).",
    ),
    ParameterEntry(
        id="growth_immigration",
        category="growth",
        label="Effet sur le PIB : immigration plus qualifiée (intensité 1)",
        value=GROWTH_EFFECT_RANGES["immigration_selection"][1],
        unit="% du PIB",
        epistemic_status="assumption",
        bounds=GROWTH_EFFECT_RANGES["immigration_selection"][::2],
        source=(
            "Basso, Mathur et Peri (2026) : +1,5 % de PIB par travailleur pour des arrivées "
            "qualifiées égales à 1 % des adultes. Jaumotte et al. (FMI, 2016) : pas de différence"
            " significative selon la qualification"
        ),
        notes=(
            "Bas : 0, si la qualification ne compte pas (FMI). Haut : 0,45, si 20 000 arrivées "
            "par an deviennent qualifiées pendant 8 ans (hypothèse : 0,3 % des adultes). Central "
            ": à mi-chemin (décision du 24 décembre 2026). Remplace 0,30."
        ),
    ),
    ParameterEntry(
        id="risk_premium_slope_central",
        category="sovereign_risk",
        label="Pente par défaut de prime de risque souveraine",
        value=RISK_PREMIUM_DEFAULT_SLOPE_BP,
        unit="pb / pt dette",
        epistemic_status="sourced",
        bounds=(0.0, 6.0),
        source="Pamies, Carnot & Patarau (2021) ; Engen-Hubbard ; CE stress test (6 pb)",
        notes="Borne empirique signalée au-delà de 200 % du PIB ; pas de plafond TPI automatique.",
    ),
    ParameterEntry(
        id="base_rate_new_debt",
        category="sovereign_risk",
        label="Taux des nouveaux emprunts avant la prime",
        value=shared_value("dette.taux_base"),
        unit="%",
        epistemic_status="sourced",
        bounds=shared_range("dette.taux_base"),
        source="AFT, émissions 2026 (3,71 %) ; marchés mi-décembre (4,2 % environ)",
        notes="Fourchette sourcée, valeur centrale choisie le 24 décembre 2026.",
    ),
    ParameterEntry(
        id="risk_premium_start",
        category="sovereign_risk",
        label="Dette à partir de laquelle la prime commence",
        value=shared_value("dette.seuil_prime"),
        unit="% PIB",
        epistemic_status="assumption",
        bounds=None,
        source="Choix commun aux trois modèles (docs/RISK_PREMIUM.md)",
        notes="En dessous, aucune prime ni remise.",
    ),
    ParameterEntry(
        id="risk_premium_slope_credible",
        category="sovereign_risk",
        label="Pente de la prime pour une réforme crédible",
        value=shared_value("dette.beta_credible"),
        unit="pb / pt dette",
        epistemic_status="assumption",
        bounds=None,
        source="Choix commun aux trois modèles (docs/RISK_PREMIUM.md)",
        notes="Bande prudente : sans cette remise, le déficit 2056 de la variante chilienne passerait de 5,0 à 6,3 % du PIB.",
    ),
    ParameterEntry(
        id="credible_debt_cut_min",
        category="sovereign_risk",
        label="Baisse de dette qui rend une réforme crédible",
        value=shared_value("dette.credit.baisse_min"),
        unit="pts de PIB",
        epistemic_status="assumption",
        bounds=None,
        source="Choix commun aux trois modèles (docs/RISK_PREMIUM.md)",
        notes="Dette moyenne 2027–2056, calculée sans prime.",
    ),
    ParameterEntry(
        id="panic_start",
        category="sovereign_risk",
        label="Panique des marchés : dette à partir de laquelle la prime accélère",
        value=shared_value("dette.panique.seuil"),
        unit="% PIB",
        epistemic_status="assumption",
        bounds=None,
        source="Choix commun aux trois modèles (docs/RISK_PREMIUM.md)",
        notes="Ne sert qu'à la seconde date de crise et à la ligne « panique ».",
    ),
    ParameterEntry(
        id="panic_slope",
        category="sovereign_risk",
        label="Panique des marchés : pente de la prime",
        value=shared_value("dette.panique.beta"),
        unit="pb / pt dette",
        epistemic_status="assumption",
        bounds=None,
        source="Choix commun aux trois modèles (docs/RISK_PREMIUM.md)",
        notes="5 pb pour une réforme crédible.",
    ),
    ParameterEntry(
        id="restructuring_debt",
        category="sovereign_risk",
        label="Restructuration forcée : niveau de dette",
        value=shared_value("dette.restructuration.dette"),
        unit="% PIB",
        epistemic_status="assumption",
        bounds=None,
        source="Choix commun aux trois modèles (docs/RISK_PREMIUM.md)",
        notes="Le modèle ne donne plus de chiffre de dette après cette date.",
    ),
    ParameterEntry(
        id="restructuring_rate",
        category="sovereign_risk",
        label="Restructuration forcée : taux des nouveaux emprunts",
        value=shared_value("dette.restructuration.taux"),
        unit="%",
        epistemic_status="assumption",
        bounds=None,
        source="Choix commun aux trois modèles (docs/RISK_PREMIUM.md)",
        notes="Atteint seulement en cas de panique des marchés dans les scénarios publiés.",
    ),
    ParameterEntry(
        id="empirical_debt_range_max",
        category="sovereign_risk",
        label="Seuil de domaine empirique dette / PIB",
        value=EMPIRICAL_DEBT_RANGE_MAX_PCT,
        unit="% PIB",
        epistemic_status="sourced",
        bounds=(180.0, 220.0),
        source="macro/risk_premium.py (EMPIRICAL_DEBT_RANGE_MAX = 2,0)",
        notes="Drapeau d'alerte au-dessus de 200 % du PIB (extrapolation hors échantillon).",
    ),
    ParameterEntry(
        id="ai_capture_status_quo",
        category="ai_capture",
        label="Captation des gains de l'IA sans réforme (Φ)",
        value=AI_CAPTURE_STATUS_QUO,
        unit="part du gain frontière",
        epistemic_status="sourced",
        bounds=shared_range("ia.captation"),
        source=(
            "OCDE (Filippucci, Gal, Laengle et Schief, 2025) : gains annuels de productivité dus à l'IA "
            "en France, rapportés à ceux des États-Unis, 0,717 / 0,993 point si l'adoption est moyenne. "
            "Valeurs mesurées sur la figure 2 de la note SUERF n° 1283 ; budget_fr_sim_test ia.captation"
        ),
        notes=(
            "Bornes : adoption lente (0,253 / 0,410) et rapide (1,051 / 1,282). S'applique aussi "
            "au statu quo. Le calcul suppose que la trajectoire des gains est celle du pays le plus avancé. "
            "Sa valeur centrale vient en partie d'estimations pour l'Europe : l'écart avec les États-Unis est "
            "peut-être compté deux fois, et les gains centraux sont peut-être trop bas."
        ),
    ),
    ParameterEntry(
        id="ai_capture_ceiling",
        category="ai_capture",
        label="Plafond de captation des gains de l'IA (Φ)",
        value=AI_CAPTURE_CEILING,
        unit="part du gain frontière",
        epistemic_status="assumption",
        bounds=(0.83, 0.95),
        source=(
            "Ordre de grandeur : FMI WP/25/67, la réglementation réduirait les gains de l'IA en "
            "Europe de « well over 30 percent » (scénarios illustratifs)"
        ),
        notes=(
            "Un plafond, pas une cible : avec les poids centraux, les leviers atteignent au plus "
            "0,83. Le FMI ne donne pas le chiffre de 0,85 ; bornes conventionnelles, au-dessus de "
            "celles de la valeur sans réforme."
        ),
    ),
    ParameterEntry(
        id="ai_capture_weight_dereg",
        category="ai_capture",
        label="Poids de l'énergie & des permis (#24) dans la captation de l'IA",
        value=AI_CAPTURE_WEIGHT_DEREG,
        unit="part de la hausse de Φ",
        epistemic_status="assumption",
        bounds=(0.0, 0.65),
        source=(
            "Cette, Lopez & Mairesse (NBER WP 19488) : la réglementation des marchés en amont "
            "freine R&D et TIC. FMI WP/25/67 teste d'autres règles (AI Act, données, professions)"
        ),
        notes=(
            "Appui partiel : aucune étude trouvée ne relie prix de l'énergie ou permis à l'adoption "
            "de l'IA par les entreprises."
        ),
    ),
    ParameterEntry(
        id="ai_capture_weight_are",
        category="ai_capture",
        label="Poids de l'assurance chômage (#11) dans la captation de l'IA",
        value=AI_CAPTURE_WEIGHT_ARE,
        unit="part de la hausse de Φ",
        epistemic_status="assumption",
        bounds=(0.0, 0.25),
        source=(
            "Aucun appui direct. IPP, rapport 55 (2025), réforme de 2021 : plus de jours "
            "travaillés, pas d'effet détecté sur contrats, salaires ou transitions"
        ),
        notes=(
            "Nul depuis le 2026-12-23 : son poids (0,175) est passé à la protection de l'emploi, "
            "mieux étayée. Canton (Commission européenne, 2026) recommande souplesse et sécurité des "
            "travailleurs ensemble, ce qui ne plaide pas pour une baisse de l'ARE."
        ),
    ),
    ParameterEntry(
        id="ai_capture_weight_epl",
        category="ai_capture",
        label="Poids de la protection de l'emploi (#10) dans la captation de l'IA",
        value=AI_CAPTURE_WEIGHT_EPL,
        unit="part de la hausse de Φ",
        epistemic_status="assumption",
        bounds=(0.0, 0.50),
        source=(
            "Canton (Commission européenne, 2026) : un point d'indice OCDE de moins (≈ écart "
            "France–Danemark) va avec 9 à 10 points d'adoption de l'IA en plus ; association, pas causalité"
        ),
        notes=(
            "Le levier le mieux étayé. 0,15 à l'origine, plus 0,175 repris de l'assurance chômage le "
            "2026-12-23 : somme des poids conservée, valeur non estimée. Voir aussi Cette, Lopez & "
            "Mairesse (NBER WP 22603) sur TIC et R&D."
        ),
    ),
    ParameterEntry(
        id="lvt_max_rent_absorption_guard",
        category="land_tax",
        label="Garde numérique d'absorption maximale de rente foncière",
        value=LVT_MAX_RENT_ABSORPTION_SHARE,
        unit="part de r_land × V0",
        epistemic_status="assumption",
        bounds=(0.80, 0.95),
        source="macro/lvt_housing.py (revue du 2026-12-19)",
        notes=(
            "Garde numérique, bornes conventionnelles : la taxe incrémentale atteint 40 % de la "
            "valeur du sol par an à 0,92, et environ 700 % à 0,995. Tout manque à gagner est affiché."
        ),
    ),
    ParameterEntry(
        id="vat_household_share",
        category="household_incidence",
        label="Part des recettes nettes de TVA payée par les ménages",
        value=VAT_HOUSEHOLD_SHARE,
        unit="part",
        epistemic_status="sourced",
        bounds=(0.56, 0.68),
        source=(
            "DG Trésor, « Analyse de la composition des recettes de TVA » (sept. 2025) : en "
            "2022, 65,1 % de la TVA nette émane des ménages, 14,1 % des APU, 19,4 % des "
            "entreprises, 1,5 % des associations. IGF (2026) : 56 % pour la seule consommation "
            "finale ; IPP (2025) : ~68 %."
        ),
        notes=(
            "Le rendement budgétaire (7,5 Md€/pt) exclut déjà la TVA payée par les APU. Rapportée à "
            "ce rendement, la part des ménages est de 65,1 / (100 − 14,1) = 75,8 %, soit 5,7 Md€ "
            "par point, répartis entre déciles selon la table d'incidence."
        ),
    ),
    ParameterEntry(
        id="vat_public_bodies_share",
        category="household_incidence",
        label="Part des recettes nettes de TVA payée par les administrations",
        value=VAT_PUBLIC_BODIES_SHARE,
        unit="part",
        epistemic_status="sourced",
        bounds=(0.12, 0.16),
        source="DG Trésor, « Analyse de la composition des recettes de TVA » (sept. 2025), 2022",
        notes="Sert à rapporter la part des ménages au rendement budgétaire, qui exclut cette TVA.",
    ),
    ParameterEntry(
        id="ifi_rendement_cible",
        category="household_incidence",
        label="IFI du panel : rendement et redevables (calés par tranche sur la DGFiP)",
        value=IFI_YIELD_TARGET_MEUR,
        unit="M€",
        epistemic_status="sourced",
        bounds=None,
        source=(
            "DGFiP Statistiques n°33 (IFI 2024) : 186 094 foyers, 2 159 M€ ; part des "
            "foyers et IFI moyen payé par tranche d'actif net taxable (1,3-2,57 / 2,57-5 / "
            "5-10 / > 10 M€). IFI 2025 : 193 600 foyers, 2 332 M€ (n°45)."
        ),
        notes=(
            "Les 186 094 ménages au patrimoine immobilier le plus élevé paient ; leur assiette "
            "est fixée tranche par tranche pour reproduire l'IFI moyen effectivement payé "
            "(plafonnement à 75 % des revenus et réductions inclus, que policyengine-fr ne "
            "modélise pas). Remplace la part déclarée uniforme de 34,5 % de la valeur de "
            "marché, qui donnait ~78 000 redevables trop riches. Valeur de contrôle : le "
            "rendement découle des redevables et des montants par tranche (IFI 2024) ; "
            "passer à 2025 demanderait les tranches 2025."
        ),
    ),
    ParameterEntry(
        id="revenus_capital_total",
        category="household_incidence",
        label="Revenus de capitaux mobiliers et plus-values mobilières déclarés (base PFU)",
        value=CAPITAL_INCOME_TOTAL_MEUR / 1_000.0,
        unit="Md€",
        epistemic_status="assumption",
        bounds=(61.0, 81.0),
        source=(
            "DGFiP, déclarations 2042 par case (données ouvertes) : dividendes, intérêts, autres "
            "revenus distribués et plus-values mobilières (2DC, 2TR, 2TS, 3VG), 59,5 Md€ en 2022, "
            "60,8 en 2023, 80,7 en 2024. 2025 : environ 66, soit 8,43 Md€ d'impôt hors barème "
            "(DGFiP Statistiques n°53) au taux de 12,8 % (notre calcul)"
        ),
        notes=(
            "Centre choisi pour une année ordinaire, entre 2025 (66) et la moyenne 2023-2025 (69). "
            "Bas : niveau 2023 ; haut : niveau 2024, gonflé par des dividendes versés en avance "
            "avant la contribution sur les hauts revenus (CDHR). Hors assurance-vie, PEA et "
            "livrets. Valeur précédente : 80, le niveau de 2024 ; le panel portait 266 Md€ avant "
            "la revue du 2026-12-22."
        ),
    ),
    ParameterEntry(
        id="revenus_capital_part_top_0_1",
        category="household_incidence",
        label="Part des revenus du capital reçue par les 0,1 % de ménages aux plus hauts revenus",
        value=CAPITAL_INCOME_SHARE_TOP_0_1,
        unit="part",
        epistemic_status="assumption",
        bounds=(0.45, 0.55),
        source=(
            "France Stratégie (2023) : 0,1 % des foyers déclarent 62 % des dividendes, 1 % en "
            "déclarent 96 % ; 0,01 % déclarent 70 % des plus-values mobilières ; DGFiP "
            "Analyses n°8 / Insee FPS 2025 : RCM = 47 % du revenu déclaré des 0,1 %"
        ),
        notes=(
            "Avec P99-P99,9 : 32 %, P90-P99 : 11 %, 90 % du bas : 7 % (classement par revenu "
            "brut du ménage). Le panel en donnait 14 % aux 0,1 % avant la revue."
        ),
    ),
    ParameterEntry(
        id="part_salaires_top_0_1",
        category="household_incidence",
        label="Part des salaires reçue par les 0,1 % de ménages aux plus hauts salaires",
        value=WAGE_SHARE_TOP_0_1,
        unit="part",
        epistemic_status="assumption",
        bounds=(0.015, 0.023),
        source=(
            "Insee, France portrait social 2025, « Très hauts salaires », figure 5 : en 2022, les "
            "0,1 % de salariés les mieux payés reçoivent 1,9 % de la masse salariale, et les 1 % "
            "en reçoivent 6,9 %. DGFiP, IRCOM (revenus 2024, tableau national) : salaires par "
            "tranche de revenu fiscal de référence"
        ),
        notes=(
            "Hypothèse : la concentration mesurée entre salariés vaut entre ménages. Bas : "
            "salaires et bénéfices professionnels des 31 700 foyers aux plus hauts revenus (IRCOM "
            "et DGFiP Analyses n°8), environ 1,5 %. Haut : 2,3 % dans le secteur privé en 2017 "
            "(Insee Première n°1800). Seuls les salaires au-dessus du 95e centile sont resserrés ; "
            "la masse totale ne change pas. Le panel donnait 3,3 % avant la correction."
        ),
    ),
    ParameterEntry(
        id="salaire_brut_par_euro_declare",
        category="household_incidence",
        label="Salaire brut par euro déclaré",
        value=GROSS_PER_DECLARED_WAGE,
        unit="ratio",
        epistemic_status="assumption",
        bounds=(1.20, 1.23),
        source=(
            "Calcul avec policyengine-fr (cotisations salariales et CSG déductible), vérifié sur "
            "deux totaux officiels de 2025 : 1 017 Md€ de revenus d'activité déclarés (DGFiP "
            "Statistiques n° 53) et 110,7 Md€ de CSG sur les revenus d'activité (CCSS, octobre 2026)"
        ),
        notes=(
            "Le total publié (1 045 Md€ en 2026) est déclaré ; le panel l'utilisait comme un total "
            "brut avant le 2026-12-26 : la CSG sur les revenus d'activité ne donnait que 91 Md€."
        ),
    ),
    ParameterEntry(
        id="part_immobilier_haut_patrimoine",
        category="household_incidence",
        label="Part asymptotique de l'immobilier dans le très haut patrimoine net",
        value=REAL_ESTATE_SHARE_TOP_ASYMPTOTE,
        unit="part",
        epistemic_status="assumption",
        bounds=(0.15, 0.30),
        source=(
            "Insee, enquête Histoire de vie et patrimoine (2021 : 67–75 % d'immobilier pour "
            "D4–D9, 53,3 % pour D10) ; Garbinti, Goupille-Lebret & Piketty (2021, DINA : "
            "~15–25 % dans le top 0,1 %, l'essentiel étant financier/professionnel)."
        ),
        notes=(
            "Courbe monotone pour les propriétaires : s_top + (0,75 − s_top) / (1 + W / 3 M€), "
            "donnant ~48 % pour D10, ~34 % pour le top 1 % et ~24 % pour le top 0,1 % en "
            "patrimoine. Le foncier est calé sur le patrimoine immobilier et la forme des "
            "revenus du capital sur le patrimoine financier."
        ),
    ),
    ParameterEntry(
        id="employer_ssc_wage_pass_through",
        category="household_incidence",
        label="Transmission aux salaires d'une baisse de cotisations employeurs (long terme)",
        value=EMPLOYER_SSC_WAGE_PASS_THROUGH,
        unit="part de l'économie employeur",
        epistemic_status="assumption",
        bounds=(0.0, 1.0),
        source=(
            "Saez, Schoefer & Seim (AER 2019, Suède) et Benzarti & Harju (JEEA 2021, Finlande) : "
            "~0 ; Bozio, Breda & Grenet (France) : transmission pour les cotisations liées à des "
            "droits ; Landais, Piketty & Saez (2011) : 100 % à long terme par convention."
        ),
        notes=(
            "Valeur centrale 0,5 (milieu de la fourchette) ; options 0,25 et 0,75 sélectionnables "
            "dans l'Atlas. Utilisée uniquement pour la vue « long terme » du tableau ménages ; la "
            "vue statutaire reste à 0."
        ),
    ),
    ParameterEntry(
        id="net_wage_share_of_gross",
        category="household_incidence",
        label="Part d'une hausse de salaire brut perçue en net (avant IR)",
        value=NET_WAGE_SHARE_OF_GROSS,
        unit="part",
        epistemic_status="sourced",
        bounds=(0.75, 0.80),
        source="Insee : salaire net ≈ 78 % du brut dans le secteur privé (cotisations salariales, CSG, CRDS).",
        notes="Appliquée uniformément ; l'impôt sur le revenu n'est pas déduit.",
    ),
)

PARAMETER_BY_ID: dict[str, ParameterEntry] = {p.id: p for p in PARAMETER_CATALOGUE}


def export_parameter_catalogue() -> list[dict[str, object]]:
    """Serialize the full parameter catalogue for atlas-export.json."""
    return [asdict(entry) for entry in PARAMETER_CATALOGUE]
