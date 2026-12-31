"""Do the draws of docs/UNCERTAINTY.md hold when households are simulated in each of them?

The published draws give the accounts the same feedback from households every time. Here the household loop runs
inside each draw (one draw of the population). ``python tools/linked_draws.py 40`` (about 15 minutes a package)."""

from __future__ import annotations

import sys

import numpy as np

from france_2040.config import START_YEAR
from france_2040.dynamic.law import build_years
from france_2040.dynamic.link import Households, solve
from france_2040.presets import PRESET_BY_ID
from france_2040.uncertainty import (
    MAIN,
    N_DRAWS,
    SEED,
    applied,
    make_draws,
    published,
    request_for,
    run_draws,
)

PACKAGES = ("paquet_complet_2040", "paquet_allege_2040")
YEARS = (2040, 2056)


def main(n: int) -> None:
    households = Households(build_years((START_YEAR, 2030, 2040, 2056), seed=1, with_cases=False))
    draws = make_draws(N_DRAWS, SEED, MAIN).head(n)
    for pid in PACKAGES:
        p = PRESET_BY_ID[pid]
        usual = run_draws(p.levers, p.financement, draws, households=published(pid)).debt_pct
        alone = run_draws(
            p.levers, p.financement, draws, households=published("statu_quo")
        ).debt_pct
        linked = np.full((n, len(YEARS)), np.nan)
        for k in range(n):
            with applied(draws, k):
                r = solve(request_for(p.levers, p.financement, draws, k), households)
            households.forget()
            for j, y in enumerate(YEARS):
                linked[k, j] = r.accounts.apu_rows[y - START_YEAR].debt_pct_gdp
        for j, y in enumerate(YEARS):
            fixed, none = usual[:, y - START_YEAR], alone[:, y - START_YEAR]
            gap = linked[:, j] - fixed
            print(
                f"{pid} {y}: percentiles 10, 50, 90 of debt: linked in each draw",
                np.round(np.nanpercentile(linked[:, j], (10, 50, 90)), 1),
                "same feedback",
                np.round(np.nanpercentile(fixed, (10, 50, 90)), 1),
                "no households",
                np.round(np.nanpercentile(none, (10, 50, 90)), 1),
                f"gap: mean {np.nanmean(gap):+.1f}, largest {np.nanmax(np.abs(gap)):.1f}",
                flush=True,
            )


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
