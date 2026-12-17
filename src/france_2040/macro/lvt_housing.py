"""LVT capitalisation (exact post-capitalisation base) and rent absorption module."""

from __future__ import annotations

from dataclasses import dataclass

from france_2040.config import HOUSEHOLD_LAND_VALUE_MD, LAND_R0_DISCOUNT_MINUS_G, LAND_TAU0


@dataclass(frozen=True)
class LvtIncrementalState:
    tau_inc: float
    delta_v_ratio: float
    post_cap_land_base_md: float
    net_yield_md: float
    rent_absorbed_share: float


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
    if cap_rate >= 0.999:
        safe_yield = min(target_yield_md, 0.92 * max_rent)
        return (safe_yield * r_land) / (max_rent - safe_yield)

    # General quadratic for arbitrary capitalisation share c in [0, 1]:
    # tau * V0 * (1 - c * tau / (r_land + tau)) = Y
    # => V0*(1-c)*tau^2 + (V0*r_land - Y)*tau - Y*r_land = 0
    a = v0_md * (1.0 - cap_rate)
    b = v0_md * r_land - target_yield_md
    c_term = -target_yield_md * r_land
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
    return LvtIncrementalState(
        tau_inc=tau_inc,
        delta_v_ratio=dv_ratio,
        post_cap_land_base_md=v1_md,
        net_yield_md=net_yield,
        rent_absorbed_share=rent_share,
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
