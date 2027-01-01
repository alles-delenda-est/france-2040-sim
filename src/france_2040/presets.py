"""Named policy packages for the France 2040 Campaign Atlas."""

from __future__ import annotations

from dataclasses import dataclass

from france_2040.config import FinancementMode


@dataclass(frozen=True)
class PresetSpec:
    id: str
    label: str
    tagline: str
    levers: dict[str, float]
    financement: dict[str, FinancementMode]


PRESETS: tuple[PresetSpec, ...] = (
    PresetSpec(
        id="statu_quo",
        label="Statu quo",
        tagline="Prolongation des règles 2026 (RGDU, suspension Loi 2025-1403, dérive COR/CE).",
        levers={},
        financement={},
    ),
    PresetSpec(
        id="consolidation_classique",
        label="Consolidation classique",
        tagline="Hausse TVA/CSG + sous-indexation uniforme des pensions et économies ONDAM/admin modérées.",
        levers={
            "tva_normal": 1.5,
            "csg_activite_delta": 0.5,
            "indexation_pensions": -1.0,
            "dep_admin_millesfeuille": 4.0,
            "ondam": -1.5,
        },
        financement={},
    ),
    PresetSpec(
        id="choc_offre_etat",
        label="Choc d'offre + Réforme de l'État",
        tagline="Bascules cotisations/IS financées par TVA & LVT + dérégulation PLU/énergie/travail.",
        levers={
            "lvt_scenario": 3.0,  # S2_IFI
            "cotis_patronales_delta": -3.0,
            "smic_rgdu_slope": 0.75,
            "is_impots_prod": -2.0,
            "travail_assurance_chomage": -10.0,
            "travail_licenciement": 0.5,
            "logement_offre_plu": 0.75,
            "energie_deregulation": 0.75,
            "dep_admin_millesfeuille": 7.0,
            "ondam": -1.5,
        },
        financement={
            "cotis_patronales_delta": "lvt_incremental",
            "smic_rgdu_slope": "tva",
            "is_impots_prod": "depenses",
        },
    ),
    # Chosen by Patrick on 30 December 2026 among the less extreme packages of docs/GOALS.md
    PresetSpec(
        id="paquet_allege_2040",
        label="Paquet allégé",
        tagline="Moins extrême que le paquet complet : ni hausse de TVA ou de CSG, ni économies sur la santé ou l'école. Retraite à 67 ans, administration −15 %, Équinoxe 2025, cotisations patronales −4 points, impôt sur le revenu −10 %, taxe sur le sol à la place de la taxe foncière. Si toutes les économies prévues se font, la dette est d'environ 120 % du PIB en 2040, puis remonte : l'objectif de 100 % n'est pas atteint.",
        levers={
            "lvt_scenario": 1.0,  # S1, equal yield
            "ir_bareme_delta": -10.0,
            "cotis_patronales_delta": -4.0,
            "travail_assurance_chomage": -10.0,
            "pension_mode": 1.0,
            "age_legal": 67.0,
            "indexation_pensions": -1.5,
            "dep_admin_millesfeuille": 15.0,
            "logement_offre_plu": 1.0,
            "energie_deregulation": 1.0,
            "immigration_selection": 1.0,
            "services_concurrence": 1.0,
        },
        financement={},
    ),
    PresetSpec(
        id="paquet_complet_2040",
        label="Paquet complet France 2040",
        tagline="Famille (AF déplafonnées + QF) + LVT S3_IFI + travail/RGDU/IS + Équinoxe 2025 (avec suppression de l'abattement de 10 %) + réforme État.",
        levers={
            "af_deplafonnement": 1.0,
            "ir_plafond_qf": 1.5,
            "lvt_scenario": 5.0,  # S3_IFI
            "tva_normal": 3.0,
            "csg_activite_delta": 1.5,
            "cotis_patronales_delta": -3.5,
            "smic_rgdu_slope": 1.0,
            "is_impots_prod": -2.0,
            "travail_licenciement": 0.75,
            "travail_assurance_chomage": -15.0,
            # Équinoxe 2025 (decision 2026-12-18, confirmed 2026-12-24): adding the
            # Chile switch means more debt until 2056 in the central and prudent bands (see
            # docs/PENSION_TRANSITION_CALIBRATION.md); that variant is kept below.
            "pension_mode": 1.0,
            "age_legal": 66.5,
            "indexation_pensions": -2.5,
            # Équinoxe 2025 tax side (decision 2026-12-17), official costing ~5.0 Md EUR
            "ir_abattement_pensions": 1.0,
            "logement_offre_plu": 1.0,
            "dep_admin_millesfeuille": 15.0,
            "ondam": -4.0,
            "dep_regalien_education": -3.0,
            "energie_deregulation": 1.0,
            "immigration_selection": 0.75,
        },
        financement={
            "af_deplafonnement": "depenses",
            "ir_plafond_qf": "depenses",
            "cotis_patronales_delta": "lvt_incremental",
            "smic_rgdu_slope": "tva",
            "is_impots_prod": "depenses",
        },
    ),
    PresetSpec(
        id="paquet_complet_variante_chili",
        label="Paquet complet — variante bascule chilienne",
        tagline="Pour comparaison : le paquet complet avec la bascule en capitalisation « à la chilienne » (CapiModel) au lieu d'Équinoxe 2025 seul. Financée par l'emprunt : plus de dette qu'avec Équinoxe 2025 seul en 2040 comme en 2056 (sans les gains de l'IA). En bande prudente, elle ne stabilise la dette que si environ quatre cinquièmes des économies prévues se font.",
        levers={
            "af_deplafonnement": 1.0,
            "ir_plafond_qf": 1.5,
            "lvt_scenario": 5.0,  # S3_IFI
            "tva_normal": 3.0,
            "csg_activite_delta": 1.5,
            "cotis_patronales_delta": -3.5,
            "smic_rgdu_slope": 1.0,
            "is_impots_prod": -2.0,
            "travail_licenciement": 0.75,
            "travail_assurance_chomage": -15.0,
            "pension_mode": 3.0,  # Chile financed single-pocket
            "age_legal": 66.5,
            "indexation_pensions": -2.5,
            # Équinoxe 2025 tax side (decision 2026-12-17), official costing ~5.0 Md EUR
            "ir_abattement_pensions": 1.0,
            "hlm_cdc_transition": 20.0,  # ESA 2010 financing only
            "logement_offre_plu": 1.0,
            "dep_admin_millesfeuille": 15.0,
            "ondam": -4.0,
            "dep_regalien_education": -3.0,
            "energie_deregulation": 1.0,
            "immigration_selection": 0.75,
        },
        financement={
            "af_deplafonnement": "depenses",
            "ir_plafond_qf": "depenses",
            "cotis_patronales_delta": "lvt_incremental",
            "smic_rgdu_slope": "tva",
            "is_impots_prod": "depenses",
        },
    ),
)

PRESET_BY_ID: dict[str, PresetSpec] = {p.id: p for p in PRESETS}
