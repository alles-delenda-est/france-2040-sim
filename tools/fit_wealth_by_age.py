"""Set ``savings.DRIFT`` so that the wealth of each generation moves as in Insee's surveys.

    python tools/fit_wealth_by_age.py [draws]

Runs the model for eleven years and corrects the drift of each age by the gap with
``savings.COHORT_GROWTH``. About three minutes for three draws. Copy the last line into savings.py.
"""

import sys

import numpy as np

from france_2040.population import build_population, savings, simulate

YEARS = 11


def main(draws: int = 3, rounds: int = 3) -> None:
    starts = [build_population(s) for s in range(1, draws + 1)]
    for _ in range(rounds):
        growth = []
        for seed, pop in enumerate(starts, 1):
            end = simulate(pop, pop.year + YEARS, seed=seed, keep_years=(pop.year + YEARS,))[1]
            growth.append(savings.cohort_growth(pop, end[pop.year + YEARS]))
        got = np.mean(growth, axis=0)
        print("model", np.round(got, 4), "published", savings.COHORT_GROWTH, flush=True)
        savings.DRIFT = savings.DRIFT + 1.3 * (savings.COHORT_GROWTH - got)
        savings.DRIFT -= np.mean(savings.DRIFT)  # a common factor changes nothing
        print("DRIFT = np.array(", np.round(savings.DRIFT, 4).tolist(), ")", flush=True)


if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:]))
