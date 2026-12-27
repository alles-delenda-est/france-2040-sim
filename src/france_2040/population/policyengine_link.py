"""Run policyengine-fr's law on this population, with policyengine-fr's own code.

policyengine-fr keeps a file of this population, turns it into individuals, tax units and families,
and adjusts the weights to published totals. Here the same code reads a population just built.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import patch

from .export import columns
from .households import Population

if TYPE_CHECKING:
    from policyengine_fr.population import SyntheticFrancePopulation

LAW_YEAR = 2025  # last year whose law is complete in policyengine-fr


def on_policyengine_fr(pop: Population) -> SyntheticFrancePopulation:
    """``.evaluate(reform)`` applies the law, ``.insee_measures(run)`` gives inequality as Insee
    measures it."""
    from policyengine_fr.population import SyntheticFrancePopulation, census

    with patch.object(census, "load_households", return_value=columns(pop)):
        return SyntheticFrancePopulation(LAW_YEAR)
