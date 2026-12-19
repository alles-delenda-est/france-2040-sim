"""LVT capitalisation (exact post-capitalisation base) and rent absorption module."""

from __future__ import annotations

from dataclasses import dataclass

from france_2040.config import HOUSEHOLD_LAND_VALUE_MD, LAND_R0_DISCOUNT_MINUS_G, LAND_TAU0
from france_2040.parameters import LVT_MAX_RENT_ABSORPTION_SHARE


@dataclass(frozen=True)
class LvtIncrementalState:
    tau_inc: float
    delta_v_ratio: float
    post_cap_land_base_md: float
    net_yield_md: float
    rent_absorbed_share: float
    requested_yield_md: float = 0.0
    shortfall_md: float = 0.0
    max_rent_md: float = 0.0
    ceiling_hit: bool = False


def solve_incremental_lvt_rate_exact(
    target_yield_md: float,
    *,
    v0_md: float = HOUSEHOLD_LAND_VALUE_MD,
    r_minus_g: float = LAND_R0_DISCOUNT_MINUS_G,
    tau0: float = LAND_TAU0,
    cap_rate: float = 1.0,
) -> float:
    """Invert exact post-capitalisation yield equation Y = tau_inc * V0 * (1 + cap_rate * dV/V0).

    When ``cap_rate = 1.0``, ``V1 = V0 * (r_land) / (r_land + tau_inc)`` where
    ``r_land = r_minus_g + tau0``, so ``Y(tau_inc) = tau_inc * V0 * r_land / (r_land + tau_inc)``,
    strictly capped below total land rent ``R = r_land * V0``.
    """
    if target_yield_md <= 0.0:
        return 0.0
    r_land = r_minus_g + tau0
    max_rent = r_land * v0_md
    # Plausibility ceiling, for every capitalisation share: the incremental LVT may raise at most
    # LVT_MAX_RENT_ABSORPTION_SHARE (0.92) of total land rent. Demand above it is not collected
    # and is surfaced via shortfall_md / ceiling_hit.
    achievable_yield = min(target_yield_md, LVT_MAX_RENT_ABSORPTION_SHARE * max_rent)
    if cap_rate >= 0.999:
        return (achievable_yield * r_land) / (max_rent - achievable_yield)

    # General quadratic for arbitrary capitalisation share c in [0, 1]:
    # tau * V0 * (1 - c * tau / (r_land + tau)) = Y
    # => V0*(1-c)*tau^2 + (V0*r_land - Y)*tau - Y*r_land = 0
    a = v0_md * (1.0 - cap_rate)
    b = v0_md * r_land - achievable_yield
    c_term = -achievable_yield * r_land
    disc = max(b * b - 4.0 * a * c_term, 0.0)
    return (-b + disc**0.5) / (2.0 * a)


def compute_incremental_lvt_state(
    target_yield_md: float,
    *,
    v0_md: float = HOUSEHOLD_LAND_VALUE_MD,
    r_minus_g: float = LAND_R0_DISCOUNT_MINUS_G,
    tau0: float = LAND_TAU0,
    cap_rate: float = 1.0,
) -> LvtIncrementalState:
    tau_inc = solve_incremental_lvt_rate_exact(
        target_yield_md,
        v0_md=v0_md,
        r_minus_g=r_minus_g,
        tau0=tau0,
        cap_rate=cap_rate,
    )
    r_land = r_minus_g + tau0
    dv_ratio = -cap_rate * (tau_inc / (r_land + tau_inc)) if tau_inc > 0 else 0.0
    v1_md = v0_md * (1.0 + dv_ratio)
    net_yield = tau_inc * v1_md
    rent_share = (tau0 + tau_inc) / max(r_land, 1e-6)
    requested = max(0.0, target_yield_md)
    max_rent_md = r_land * v0_md
    raw_shortfall = max(0.0, requested - net_yield)
    shortfall_md = raw_shortfall if raw_shortfall > 1e-6 else 0.0
    return LvtIncrementalState(
        tau_inc=tau_inc,
        delta_v_ratio=dv_ratio,
        post_cap_land_base_md=v1_md,
        net_yield_md=net_yield,
        rent_absorbed_share=rent_share,
        requested_yield_md=requested,
        shortfall_md=shortfall_md,
        max_rent_md=max_rent_md,
        ceiling_hit=shortfall_md > 0.0,
    )


def compute_rent_absorption_share(
    years_since_reform: int,
    *,
    is_tight_zone: bool,
    plu_dereg_intensity: float = 0.0,
) -> float:
    """Private-tenant rent absorption coupled inversely to #17 PLU/ZAN supply deregulation."""
    s_h = 0.275 if is_tight_zone else 0.20
    eta_y = 0.70
    if years_since_reform <= 2:
        pi_base = 0.60 if is_tight_zone else 0.45
    elif years_since_reform <= 8:
        pi_base = 0.45 if is_tight_zone else 0.35
    else:
        pi_base = 0.30 if is_tight_zone else 0.25
    # Planning deregulation (#17) lowers supply-bottleneck pass-through by up to 55%
    pi_effective = pi_base * (1.0 - 0.55 * min(max(plu_dereg_intensity, 0.0), 1.0))
    return s_h * eta_y * pi_effective
