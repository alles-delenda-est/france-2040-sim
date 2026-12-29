"""Long-run effects of the reforms on the level of GDP (docs/GROWTH_EFFECTS.md).

Each lever has a low, central and high effect size (``parameters.GROWTH_EFFECT_RANGES``). A band
is a consistent mood about the reforms, not a common multiplier: the prudent band takes LOW gains
and HIGH costs, the ambitious band the opposite. The very pessimistic case (``sigma_zero_floor``)
counts no gain at all and keeps the costs at their high value (Patrick, 2026-12-23).

Taxes on labour have a second effect, on the number of jobs (``JOBS_EFFECT_RANGES``), with the same
rules. It is kept apart because each job created also saves unemployment benefits.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Literal

from france_2040.config import EpistemicBand
from france_2040.parameters import (
    CORPORATE_BUILD_UP_YEARS,
    CORPORATE_START_DELAY_YEARS,
    GROWTH_EFFECT_RANGES,
    JOBS_EFFECT_RANGES,
    REFERENCE_LEGAL_AGE,
    SHARED_YIELD_TO_2026,
    YIELD_CSG_ALL_BASES_MD_PER_PT,
    YIELD_TVA_NORMAL_MD_PER_PT,
    YOUTH_BUILD_UP_YEARS,
)

EffectSize = Literal["basse", "centrale", "haute"]
_INDEX: dict[EffectSize, int] = {"basse": 0, "centrale": 1, "haute": 2}
GAIN_SIZE: dict[EpistemicBand, EffectSize] = {
    "prudent": "basse",
    "central": "centrale",
    "ambitieux": "haute",
}
COST_SIZE: dict[EpistemicBand, EffectSize] = {
    "prudent": "haute",
    "central": "centrale",
    "ambitieux": "basse",
}

# Size of the corporate-tax effect: the band's own value by default, or the reader's choice.
CORPORATE_EFFECT_LABELS: dict[EffectSize, str] = {
    "basse": "Effet faible",
    "centrale": "Effet central",
    "haute": "Effet élevé",
}

# Result channels shown in the Atlas -> levers they contain.
CHANNELS: dict[str, tuple[str, ...]] = {
    "labour_wedge": ("cotis_patronales_delta", "smic_rgdu_slope", "travail_assurance_chomage"),
    "age_legal_participation": ("age_legal",),
    "housing_plu_mobility": ("logement_offre_plu",),
    "corporate_capital_is": ("is_impots_prod",),
    "energy_industrial": ("energie_deregulation",),
    "immigration_mix": ("immigration_selection",),
    "services_competition": ("services_concurrence",),
    "youth_jobs": ("emploi_jeunes",),
    "household_taxes": ("tva_normal", "csg_activite_delta", "ir_bareme_delta"),
}
# Jobs that depend on taxes on labour: one channel of its own, for all of them together.
JOBS_CHANNEL = "labour_tax_jobs"
CORPORATE_CHANNEL = "corporate_capital_is"
YOUTH_CHANNEL = "youth_jobs"
STANDARD_BUILD_UP_YEARS = 8.0
# Levers whose RISE lowers GDP; for the others a higher setting raises it.
_TAX_LIKE = frozenset(
    {
        "cotis_patronales_delta",
        "travail_assurance_chomage",
        "is_impots_prod",
        "tva_normal",
        "csg_activite_delta",
        "ir_bareme_delta",
    }
)


def build_up_share(channel: str, idx: int) -> float:
    """Share of a channel's lasting effect reached in year ``idx`` (0 = 2026; reforms start at 1).

    Investment is slow to respond to the corporate tax: same rule as ``budget_fr_sim_test``, a
    straight line from ``offre.t0.is`` to ``offre.lag.is`` years after the reform starts.
    """
    if idx <= 0:
        return 0.0
    if channel == YOUTH_CHANNEL:
        return min(1.0, idx / YOUTH_BUILD_UP_YEARS)
    if channel != CORPORATE_CHANNEL:
        return min(1.0, idx / STANDARD_BUILD_UP_YEARS)
    years = CORPORATE_BUILD_UP_YEARS - CORPORATE_START_DELAY_YEARS
    return min(1.0, max(0.0, (idx - 1 - CORPORATE_START_DELAY_YEARS) / years))


def validate_corporate_effect(size: str | None) -> None:
    if size is not None and size not in _INDEX:
        raise ValueError(f"corporate_effect must be None or one of {tuple(_INDEX)}, got {size!r}")


def effect_size(
    band: EpistemicBand,
    *,
    is_gain: bool,
    very_pessimistic: bool = False,
    choice: EffectSize | None = None,
) -> EffectSize | None:
    """Which size applies; None = the effect is not counted (a gain in the very pessimistic case)."""
    if very_pessimistic and is_gain:
        return None
    if choice is not None:
        return choice
    if very_pessimistic:
        return "haute"
    return (GAIN_SIZE if is_gain else COST_SIZE)[band]


def size_index(size: EffectSize) -> int:
    """Position of a size in the (low, central, high) values."""
    return _INDEX[size]


def growth_effects_pct(
    levers: Mapping[str, float],
    band: EpistemicBand,
    *,
    vat_financing_md: float = 0.0,
    csg_financing_md: float = 0.0,
    very_pessimistic: bool = False,
    corporate_effect: EffectSize | None = None,
) -> dict[str, float]:
    """Effect of each lever on the level of GDP, in %, once the reforms are fully in place.

    ``vat_financing_md`` and ``csg_financing_md`` (2026 euros) are the VAT and CSG raised to pay for tax cuts:
    they cost growth like the levers do. The tax that finances the Chile transition is NOT
    included: its cost is booked year by year in macro/tax_financing.py. Jobs that depend on taxes
    on labour are not included either: see ``jobs_effects_pct``.
    """
    return _effects_pct(
        GROWTH_EFFECT_RANGES,
        levers,
        band,
        vat_financing_md=vat_financing_md,
        csg_financing_md=csg_financing_md,
        very_pessimistic=very_pessimistic,
        corporate_effect=corporate_effect,
    )


def legal_age_effect_per_year_pct(band: EpistemicBand, *, very_pessimistic: bool = False) -> float:
    """Lasting effect on GDP, in %, of each year added to the legal age by its link to life expectancy:
    that of the ``age_legal`` lever. The link adds a few weeks a year, so no build-up on top."""
    return growth_effects_pct(
        {"age_legal": REFERENCE_LEGAL_AGE + 1.0}, band, very_pessimistic=very_pessimistic
    )["age_legal"]


def jobs_effects_pct(
    levers: Mapping[str, float],
    band: EpistemicBand,
    *,
    vat_financing_md: float = 0.0,
    csg_financing_md: float = 0.0,
    very_pessimistic: bool = False,
) -> dict[str, float]:
    """The same, for the jobs that depend on taxes on labour. Adds up with ``growth_effects_pct``."""
    return _effects_pct(
        JOBS_EFFECT_RANGES,
        levers,
        band,
        vat_financing_md=vat_financing_md,
        csg_financing_md=csg_financing_md,
        very_pessimistic=very_pessimistic,
    )


def _effects_pct(
    ranges: Mapping[str, tuple[float, float, float]],
    levers: Mapping[str, float],
    band: EpistemicBand,
    *,
    vat_financing_md: float,
    csg_financing_md: float,
    very_pessimistic: bool,
    corporate_effect: EffectSize | None = None,
) -> dict[str, float]:
    validate_corporate_effect(corporate_effect)
    out: dict[str, float] = {}
    for lever, values in ranges.items():
        setting = levers.get(lever, 64.0 if lever == "age_legal" else 0.0)
        if lever == "age_legal":
            # Same two-year floor below current law as macro/pensions.py and simulator.py
            setting = max(setting - 64.0, -2.0)  # years above or below current law
        elif lever == "tva_normal":
            setting += vat_financing_md / (YIELD_TVA_NORMAL_MD_PER_PT * SHARED_YIELD_TO_2026)
        elif lever == "csg_activite_delta":
            setting += csg_financing_md / (YIELD_CSG_ALL_BASES_MD_PER_PT * SHARED_YIELD_TO_2026)
        stimulus = -setting if lever in _TAX_LIKE else setting
        size = effect_size(
            band,
            is_gain=stimulus > 0.0,
            very_pessimistic=very_pessimistic,
            choice=corporate_effect if lever == "is_impots_prod" else None,
        )
        out[lever] = 0.0 if size is None or stimulus == 0.0 else stimulus * values[_INDEX[size]]
    return out


def by_channel(effects: Mapping[str, float]) -> dict[str, float]:
    return {ch: sum(effects[lever] for lever in levers) for ch, levers in CHANNELS.items()}
