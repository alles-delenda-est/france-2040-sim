"""Pay near the minimum wage follows it; average pay does not change (dynamic/pay.py)."""

import dataclasses
from types import SimpleNamespace

import numpy as np
import pytest

from france_2040.dynamic import pay as P
from france_2040.dynamic.parameters import SMIC_GROSS_YEAR_2025 as SMIC

AVERAGE, MINIMUM = 1.007**14, 1.0035**14  # real growth from 2026 to 2040


@dataclasses.dataclass
class Persons:
    salaire_brut: np.ndarray
    mois_travailles: np.ndarray
    ind_to_hh: np.ndarray


@pytest.fixture
def law():
    multiple = np.array([0.0, 0.5, 1.0, 1.05, 1.3, 1.6, 2.0, 3.0, 8.0])
    months = np.array([0, 12, 12, 6, 12, 12, 12, 12, 12])
    pop = Persons(
        salaire_brut=multiple * SMIC * months / 12.0 * AVERAGE,
        mois_travailles=months,
        ind_to_hh=np.arange(multiple.size),
    )
    return SimpleNamespace(pop=pop, weights=np.linspace(1.0, 3.0, multiple.size))


def test_multiples_count_a_full_year_in_2026(law):
    got = P.multiples(law.pop, AVERAGE)
    assert got == pytest.approx([0.0, 0.5, 1.0, 1.05, 1.3, 1.6, 2.0, 3.0, 8.0])


def test_the_minimum_wage_and_the_average_are_both_kept(law):
    wage = P.follow_minimum_wage(law, AVERAGE, MINIMUM)
    after = P.spread_pay(law.pop, wage, AVERAGE)
    total = [np.sum(law.weights * p.salaire_brut) for p in (law.pop, after)]
    assert total[1] == pytest.approx(total[0])
    growth = after.salaire_brut[1:] / (law.pop.salaire_brut[1:] / AVERAGE)
    assert growth[1:3] == pytest.approx(MINIMUM)  # from 1 to 1.1 times the minimum wage
    assert MINIMUM < growth[0] < AVERAGE  # few hours: not all of them at the minimum by the hour
    assert np.all(np.diff(growth[1:]) >= -1e-9)  # nobody overtakes anybody
    assert growth[-3:] == pytest.approx(growth[-1])  # one pace from twice the minimum wage
    assert growth[-1] > AVERAGE


def test_nothing_moves_when_the_minimum_wage_follows_pay(law):
    wage = P.follow_minimum_wage(law, AVERAGE, AVERAGE)
    assert P.spread_pay(law.pop, wage, AVERAGE).salaire_brut == pytest.approx(law.pop.salaire_brut)


def test_share_following_as_published():
    """Insee-Dares: nearly all of it from 1 to 1.1, half at 1.4 to 1.5; nothing above 2."""
    got = P.share_following([0.4, 1.0, 1.1, 1.45, 2.0, 5.0])
    assert got == pytest.approx([0.75, 1, 1, 0.5, 0, 0])
    # The lowest-paid fifth over the year, by hourly pay (Insee-Dares 2024, dossier 3, table 1)
    hourly = P.share_following([1.0, 1.175, 1.45, 1.8, 2.5])
    assert np.dot([0.190, 0.479, 0.217, 0.066, 0.049], hourly) == pytest.approx(0.75, abs=0.03)
