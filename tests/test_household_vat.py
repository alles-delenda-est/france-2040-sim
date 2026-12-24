"""VAT in the household table: what households pay, and what comes back with higher prices.

Worked example, one point of the standard rate (Md EUR a year):
| step                                                     | result |
| budget yield, net of the VAT paid by public bodies       |  7.50  |
| paid by households: 65.1 / (100 - 14.1) = 75.8 %         |  5.68  |
| comes back through indexation: 20 % of 7.50              |  1.50  |
| net loss of households                                   |  4.18  |

Pensions and benefits that follow prices all rise by the same percentage, as in reality.
"""

from __future__ import annotations

import numpy as np
import pytest

from france_2040.parameters import PARAMETER_BY_ID, VAT_HOUSEHOLD_SHARE
from france_2040.tax_benefit.household_vat import (
    HOUSEHOLD_SHARE_OF_VAT_YIELD,
    indexation_rate,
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


def test_everything_indexed_rises_by_the_same_percentage():
    """3 households standing for 1 million each, with 20,000, 10,000 and 5,000 EUR of pensions or
    benefits: 35 Md EUR in all. One point gives back 1.5 Md EUR, so +4.2857 % for everyone.
    | household | indexed income | gain  |
    | 1         | 20,000         | 857.1 |
    | 2         | 10,000         | 428.6 |
    | 3         |  5,000         | 214.3 |"""
    w = np.array([1e6, 1e6, 1e6])
    income = np.array([20_000.0, 10_000.0, 5_000.0])
    assert indexation_rate(income, w, vat_points=1.0) == pytest.approx(0.042857, abs=1e-6)
    gain = indexation_rate(income, w, vat_points=1.0) * income
    assert gain == pytest.approx([857.1, 428.6, 214.3], abs=0.05)
    # A cut in the rate is symmetric, and no change gives nothing
    assert indexation_rate(income, w, vat_points=-1.0) == pytest.approx(-0.042857, abs=1e-6)
    assert indexation_rate(np.zeros(3), w, vat_points=0.0) == 0.0


def test_total_is_kept_with_unequal_weights():
    rng = np.random.default_rng(0)
    w = rng.uniform(1e3, 5e3, 500)
    income = rng.uniform(0.0, 40_000.0, 500)
    gain = indexation_rate(income, w, vat_points=3.371) * income
    assert float(np.sum(w * gain)) / 1e9 == pytest.approx(indexation_total_md(3.371))


def test_no_one_to_receive_it_is_an_error():
    with pytest.raises(ValueError, match="pension or benefit"):
        indexation_rate(np.zeros(2), np.ones(2), vat_points=1.0)
