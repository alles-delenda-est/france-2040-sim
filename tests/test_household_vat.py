"""VAT in the household table: what households pay, and what comes back with higher prices.

Worked example, one point of the standard rate (Md EUR a year):
| step                                                     | result |
| budget yield, net of the VAT paid by public bodies       |  7.50  |
| paid by households: 65.1 / (100 - 14.1) = 75.8 %         |  5.68  |
| comes back through indexation: 20 % of 7.50              |  1.50  |
|   of which pensions, 78 % (IPP: 1.8 of 2.3)              |  1.17  |
|   of which other indexed benefits, 22 %                  |  0.33  |
| net loss of households                                   |  4.18  |
"""

from __future__ import annotations

import numpy as np
import pytest

from france_2040.parameters import PARAMETER_BY_ID, VAT_HOUSEHOLD_SHARE
from france_2040.tax_benefit.household_vat import (
    HOUSEHOLD_SHARE_OF_VAT_YIELD,
    indexation_gain,
    indexation_total_md,
    vat_paid_total_md,
)


def test_worked_example_for_one_point():
    assert pytest.approx(0.758, abs=5e-4) == HOUSEHOLD_SHARE_OF_VAT_YIELD
    assert vat_paid_total_md(1.0) == pytest.approx(5.68, abs=0.005)
    assert indexation_total_md(1.0) == pytest.approx(1.50, abs=1e-9)
    assert vat_paid_total_md(1.0) - indexation_total_md(1.0) == pytest.approx(4.18, abs=0.005)


def test_households_public_bodies_and_the_rest_add_up():
    """DG Tresor 2025: 65.1 % households, 14.1 % public bodies, 20.9 % businesses and associations."""
    assert (
        pytest.approx(0.651) == VAT_HOUSEHOLD_SHARE == PARAMETER_BY_ID["vat_household_share"].value
    )
    public = PARAMETER_BY_ID["vat_public_bodies_share"].value
    assert public == pytest.approx(0.141)
    assert VAT_HOUSEHOLD_SHARE + public + 0.194 + 0.015 == pytest.approx(1.0, abs=2e-3)


def test_who_receives_the_indexation():
    """3 households standing for 1 million each. Pensions of 20,000 and 10,000 EUR, benefits of
    5,000 EUR for the third. One point: 1,170 M EUR to pensions, 330 M EUR to benefits.
    | household | share        | gain            |
    | 1         | 2/3 pensions | 1,170 x 2/3 = 780 |
    | 2         | 1/3 pensions | 1,170 x 1/3 = 390 |
    | 3         | all benefits | 330             |"""
    w = np.array([1e6, 1e6, 1e6])
    gain = indexation_gain(
        np.array([20_000.0, 10_000.0, 0.0]), np.array([0.0, 0.0, 5_000.0]), w, vat_points=1.0
    )
    assert gain == pytest.approx([780.0, 390.0, 330.0])
    # A cut in the rate is symmetric, and no change gives nothing
    down = indexation_gain(
        np.array([20_000.0, 10_000.0, 0.0]), np.array([0.0, 0.0, 5_000.0]), w, vat_points=-1.0
    )
    assert down == pytest.approx(-gain)
    assert not np.any(indexation_gain(np.zeros(3), np.zeros(3), w, vat_points=0.0))


def test_total_is_kept_with_unequal_weights():
    rng = np.random.default_rng(0)
    w = rng.uniform(1e3, 5e3, 500)
    pension = rng.uniform(0.0, 40_000.0, 500)
    benefits = rng.uniform(0.0, 9_000.0, 500)
    gain = indexation_gain(pension, benefits, w, vat_points=3.371)
    assert float(np.sum(w * gain)) / 1e9 == pytest.approx(indexation_total_md(3.371))


def test_no_one_to_receive_it_is_an_error():
    w = np.ones(2)
    with pytest.raises(ValueError, match="pension"):
        indexation_gain(np.zeros(2), np.ones(2), w, vat_points=1.0)
    with pytest.raises(ValueError, match="benefit"):
        indexation_gain(np.ones(2), np.zeros(2), w, vat_points=1.0)


def test_same_indexation_as_the_budget():
    """The household table gives back what the public accounts book as paid back."""
    share = PARAMETER_BY_ID["vat_indexation_clawback"].value
    assert indexation_total_md(3.0) == pytest.approx(share * 3.0 * 7.5)
