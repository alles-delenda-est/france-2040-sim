"""Household population with real families, sampled by income group, that lives through time.

``build_population`` draws the base year, ``simulate`` moves it forward year by year and
``policyengine_link`` runs policyengine-fr's law on it. See docs/HOUSEHOLD_POPULATION.md.
"""

from .dynamics import DynamicsSettings, simulate, step_year
from .households import Population, build_population
from .strata import DEFAULT_STRATA, IncomeStratum, restratify, strata_report, stratum_of

__all__ = [
    "DEFAULT_STRATA",
    "DynamicsSettings",
    "IncomeStratum",
    "Population",
    "build_population",
    "restratify",
    "simulate",
    "step_year",
    "strata_report",
    "stratum_of",
]
