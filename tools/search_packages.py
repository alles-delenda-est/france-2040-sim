"""Look for the packages that come closest to the goals of docs/GOALS.md.

1. Each lever, added to the land value tax, at both ends of its range: change of the median living standard and of debt in 2040.
2. A linear programme picks the mix with the highest median for a given debt, as if effects added up.
3. The full model runs that mix; the debt asked for is moved until the full model gives the target.

The mix is close to the best, not proved to be the best: effects do not quite add up.
Needs scipy, which the package itself does not use. ``python tools/search_packages.py 100 108`` (ten minutes)."""

from __future__ import annotations

import sys

import numpy as np
from scipy.optimize import linprog

from france_2040.dynamic.goals import YEARS, measure
from france_2040.dynamic.law import build_years
from france_2040.dynamic.link import Households, solve
from france_2040.levers import LEVER_BY_ID, LEVERS
from france_2040.simulator import SimulationRequest

# No costed effect on these goals, or only a way of financing debt
LEFT_OUT = {"hlm_cdc_transition", "logement_loyers", "travail_licenciement", "lvt_scenario"}
FIXED = {"lvt_scenario": 1.0}  # same yield, more winners than losers under 40
NEUTRAL = {"age_legal": 64.0, "ir_plafond_qf": 1.0}
CLOSE_ENOUGH = 1.5  # points of GDP


def run(households: Households, levers: dict[str, float]) -> dict[str, float]:
    r = solve(SimulationRequest(levers=levers, financement={}, ai_enabled=False), households)
    households.forget()
    return measure(r)


def ends(lever) -> list[float]:
    if lever.id == "pension_mode":
        return [1.0]  # Équinoxe 2025
    if lever.id == "csg_activite_delta":
        return [lever.max_val]  # a cut of 3 points would turn the rates on pensions upside down
    return [v for v in (lever.min_val, lever.max_val) if v != NEUTRAL.get(lever.id, 0.0)]


def pick(effects, base, debt: float) -> dict[str, float] | None:
    keys = list(effects)
    median = np.array([effects[k][0] for k in keys])
    rows = [[effects[k][1] for k in keys]]
    for lever in {k[0] for k in keys}:  # one end of the range or the other
        rows.append([float(k[0] == lever) for k in keys])
    limits = [debt - base["debt_pct"]] + [1.0] * (len(rows) - 1)
    # The 0.02 keeps out levers that change nothing
    found = linprog(0.02 - median, A_ub=np.array(rows), b_ub=limits, bounds=(0.0, 1.0))
    if not found.success:
        return None
    levers = dict(FIXED)
    for (lever, end), x in zip(keys, found.x, strict=True):
        start, step = NEUTRAL.get(lever, 0.0), LEVER_BY_ID[lever].step
        value = round(round((start + x * (end - start)) / step) * step, 3)
        if abs(value - start) > 1e-9:
            levers[lever] = value
    return levers


def main(targets: list[float]) -> None:
    households = Households(build_years(YEARS, seed=1, with_cases=False))
    # Every package has a legal age that follows life expectancy: effects are counted against one that has it too
    base, effects = run(households, FIXED), {}
    for lever in LEVERS:
        if lever.id in LEFT_OUT:
            continue
        for end in ends(lever):
            got = run(households, FIXED | {lever.id: end})
            effects[lever.id, end] = tuple(
                got[k] - base[k] for k in ("median_vs_2026_pct", "debt_pct")
            )
            print(f"{lever.id} = {end:g}: median %+.2f, debt %+.1f" % effects[lever.id, end])
    for target in targets:
        asked, got, best = target - 7.0, None, None
        for _ in range(8):
            levers = pick(effects, base, asked)
            if levers is None:  # nothing goes that low: ask for less
                asked += 5.0
                continue
            got = run(households, levers)
            far = got["debt_pct"] - target
            if best is None or abs(far) < abs(best[1]["debt_pct"] - target):
                best = levers, got
            if abs(far) < CLOSE_ENOUGH:
                break
            asked -= 0.7 * far  # less than the whole gap: levers move by steps
        if best is None:
            print(f"\nDebt {target:g} %: no mix found")
            continue
        levers, got = best
        print(f"\nDebt {target:g} %:", levers, {k: round(v, 1) for k, v in got.items()}, sep="\n")


if __name__ == "__main__":
    main([float(x) for x in sys.argv[1:]] or [100.0, 108.0])
