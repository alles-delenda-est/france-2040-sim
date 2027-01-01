"""How likely each package is to reach measurable goals, given what we do not know.

A fixed set of joint draws of the uncertain inputs is applied to the public accounts, with and
without reform (same draw for both). Nothing is estimated again here: every draw goes through
``run_simulation`` itself, with other values for its parameters. Method, sources and limits:
docs/UNCERTAINTY.md. Results: ``python -m france_2040.uncertainty_report``.

Low, central and high values are read as the 10th, 50th and 90th percentiles, joined by two half-normal
curves (``two_piece``). The published central run is therefore near the middle of the draws, with one
exception: it assumes that 100 % of the planned savings happen, and the draws do not.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field, fields, replace
from statistics import NormalDist
from typing import Any, Literal

import numpy as np

from france_2040 import simulator
from france_2040.config import END_YEAR, EPS_DEMAND, GDP_2025_MD, START_YEAR, FinancementMode
from france_2040.macro import (
    apu_e1_e12,
    growth_effects,
    profit_shifting,
    reference_path,
    risk_premium,
    tax_financing,
)
from france_2040.macro.household_feedback import NO_FEEDBACK, HouseholdFeedback, published
from france_2040.parameters import GROWTH_EFFECT_RANGES, JOBS_EFFECT_RANGES
from france_2040.population.tables import insee_population
from france_2040.presets import PRESETS
from france_2040.shared_assumptions import (
    shared_assumptions,
    shared_range,
    shared_reference,
    shared_value,
)
from france_2040.simulator import SimulationRequest, run_simulation

SEED = 20261227
N_DRAWS = 5000
YEARS = np.arange(START_YEAR, END_YEAR + 1)
N_YEARS = len(YEARS)
NEVER = 9999  # "no crisis by 2056"
Z90 = NormalDist().inv_cdf(0.9)
Z_LIMIT = NormalDist().inv_cdf(0.99)  # draws beyond the 1st and 99th percentiles are held there

Dependence = Literal["source", "independent", "common"]


# ---------------------------------------------------------------------------------------------
# 1. The uncertain inputs
# ---------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Item:
    """One uncertain number. Items with the same ``factor`` come from the same underlying estimate, so
    they move together. ``good``: +1 if a high value helps the packages, -1 if it hurts (used only when
    every reform input is given the same luck); 0 for the state of the world, never tied to reforms."""

    id: str
    factor: str
    low: float
    central: float
    high: float
    good: int
    unit: str
    source: str
    floor: float = 0.0
    ceiling: float = np.inf


def _around(central: float, ends: tuple[float, float]) -> tuple[float, float, float]:
    return ends[0], central, ends[1]


_CATALOGUE = "budget_fr_sim_test, "
WORLD: tuple[Item, ...] = (
    Item(
        "productivity",
        "productivity",
        0.4,
        0.7,
        1.0,
        0,
        "% a year from 2028",
        "COR, Rapport annuel, June 2026, part 1, ch. 1, section on productivity: reference 0.7, "
        "variants 0.4 and 1.0; the averages of the last 25, 15 and 35 years. PDF and data file read",
        floor=-1.0,
    ),
    Item(
        "new_debt_rate",
        "new_debt_rate",
        3.0,
        4.0,
        5.0,
        0,
        "%, before the risk premium",
        "Centre: dette.taux_base. Width: our calculation on Eurostat (irt_lt_mcby_a, nama_10_gdp): "
        "the 30-year averages of France's real 10-year rate since 1986 have a standard deviation of "
        "0.75 point (11 overlapping windows), so 1 point each side. The catalogue's own range "
        "(3.75 to 4.4) is about today's rate, not a 30-year average",
    ),
    Item(
        "premium_slope",
        "premium_slope",
        *_around(shared_value("dette.beta"), shared_range("dette.beta")),
        0,
        "basis points per point of debt above 119 %",
        _CATALOGUE + "dette.beta (docs/RISK_PREMIUM.md)",
    ),
    Item(
        "health_ageing",
        "health_ageing",
        *_around(shared_value("ref.derive.a_sante"), shared_range("ref.derive.a_sante")),
        0,
        "point of GDP a year",
        _CATALOGUE
        + "ref.derive.a_sante: European Commission, 2024 Ageing Report. Low: health alone; "
        "high: the report's risk scenario",
    ),
    Item(
        "other_spending",
        "other_spending",
        *_around(shared_value("ref.derive.b_autres"), shared_range("ref.derive.b_autres")),
        0,
        "point of GDP a year",
        _CATALOGUE + "ref.derive.b_autres (internal estimate on Eurostat data)",
    ),
    Item(
        "tax_thresholds",
        "tax_thresholds",
        *_around(shared_value("ref.derive.recettes"), shared_range("ref.derive.recettes")),
        0,
        "point of GDP a year",
        _CATALOGUE + "ref.derive.recettes (low: thresholds follow pay; high: all follow prices)",
    ),
    Item(
        "tax_take",
        "tax_take",
        *_around(shared_value("fisc.eps_offre"), shared_range("fisc.eps_offre")),
        0,
        "euro of balance per euro of lasting GDP",
        _CATALOGUE + "fisc.eps_offre",
    ),
    Item(
        "multiplier",
        "multiplier",
        *_around(shared_value("dem.m.prestations"), shared_range("dem.m.prestations")),
        0,
        "euro of GDP lost at first per euro of savings",
        _CATALOGUE + "dem.m.prestations (same centre as the model's 0.45)",
    ),
    Item(
        "unemployment_2040",
        "unemployment_2040",
        5.0,
        7.0,
        10.0,
        0,
        "% of the labour force; employment goal only",
        "COR, June 2026, figure 1.11: reference 7, variants 5 and 10. Data file read",
    ),
)

_LABOUR = "labour_supply"
_LABOUR_JOBS = "labour_tax_jobs"
_GROWTH_FACTOR = {
    # Four taxes on work or consumption, one labour-supply elasticity (0.25; 0.15 to 0.40)
    "cotis_patronales_delta": _LABOUR,
    "csg_activite_delta": _LABOUR,
    "tva_normal": _LABOUR,
    "ir_bareme_delta": _LABOUR,
}
_JOBS_FACTOR = {
    # One OECD estimate (Bassanini and Duval 2006); the VAT effect rests on another assumption
    "cotis_patronales_delta": _LABOUR_JOBS,
    "csg_activite_delta": _LABOUR_JOBS,
    "ir_bareme_delta": _LABOUR_JOBS,
}
# Taxes that the packages raise: a small effect on growth is good news for them
_RAISED = frozenset({"csg_activite_delta", "tva_normal", "ir_bareme_delta"})
_GROWTH_SOURCE = "docs/GROWTH_EFFECTS.md"

REFORM: tuple[Item, ...] = (
    Item(
        "savings_share",
        "savings_share",
        0.38,
        0.60,
        0.82,
        +1,
        "share of planned spending savings that happen",
        "UK National Audit Office, HC 291, 20 July 2010, summary, paragraph 7 (PDF read): of 2.8 bn "
        "pounds of reported savings reviewed, 38 % were real and lasting, 44 % uncertain, 18 % not "
        "real or much overstated. Low: the 38 %; high: 38 + 44; centre: half of the uncertain ones",
        ceiling=1.0,
    ),
    *(
        Item(
            f"growth:{lever}",
            _GROWTH_FACTOR.get(lever, f"growth:{lever}"),
            *values,
            -1 if lever in _RAISED else +1,
            "% of GDP per unit of the lever",
            _GROWTH_SOURCE,
        )
        for lever, values in GROWTH_EFFECT_RANGES.items()
    ),
    *(
        Item(
            f"jobs:{lever}",
            _JOBS_FACTOR.get(lever, f"jobs:{lever}"),
            *values,
            -1 if lever in _RAISED else +1,
            "% of GDP per unit of the lever",
            _GROWTH_SOURCE,
        )
        for lever, values in JOBS_EFFECT_RANGES.items()
    ),
    Item(
        "vat_leakage",
        "vat_leakage",
        *_around(shared_value("comp.theta.tva"), shared_range("comp.theta.tva")),
        -1,
        "share of the yield",
        _CATALOGUE + "comp.theta.tva",
    ),
    Item(
        "vat_indexation",
        "vat_indexation",
        *_around(
            shared_value("comp.offset.tva_indexation"), shared_range("comp.offset.tva_indexation")
        ),
        -1,
        "share of the yield",
        _CATALOGUE + "comp.offset.tva_indexation",
    ),
    Item(
        "profit_shifting",
        "profit_shifting",
        *_around(shared_value("comp.theta.is"), shared_range("comp.theta.is")),
        +1,  # every package that touches corporate tax cuts it: more profits come back
        "share of the yield",
        _CATALOGUE + "comp.theta.is",
    ),
    Item(
        "profit_return",
        "profit_return",
        *_around(shared_value("comp.is.asym_baisse"), shared_range("comp.is.asym_baisse")),
        +1,
        "reaction to a cut, relative to a rise",
        _CATALOGUE + "comp.is.asym_baisse",
        ceiling=1.0,
    ),
    Item(
        "pension_age_leakage",
        "pension_age_leakage",
        *_around(shared_value("comp.offset.age_legal"), shared_range("comp.offset.age_legal")),
        -1,
        "share of the saving paid as other benefits",
        _CATALOGUE + "comp.offset.age_legal",
    ),
)
ITEMS: tuple[Item, ...] = WORLD + REFORM
_ADDED = ("growth:services_concurrence", "growth:emploi_jeunes")
ITEM_BY_ID: dict[str, Item] = {i.id: i for i in ITEMS}

FACTOR_LABELS: dict[str, str] = {
    "productivity": "Trend productivity",
    "new_debt_rate": "Interest rate on new debt",
    "premium_slope": "Risk premium slope",
    "health_ageing": "Health and long-term care costs",
    "other_spending": "Drift of other public spending",
    "tax_thresholds": "Receipts from thresholds that lag behind pay",
    "tax_take": "Tax collected on extra GDP",
    "multiplier": "Short-run cost of savings (multiplier)",
    "unemployment_2040": "Unemployment without reform",
    "recessions": "Recessions",
    "budget_shocks": "Ordinary budget surprises",
    "savings_share": "Share of planned savings achieved",
    "labour_supply": "Response of hours worked to taxes",
    "labour_tax_jobs": "Response of jobs to taxes on work",
    "growth:is_impots_prod": "Growth effect of corporate tax",
    "growth:travail_assurance_chomage": "Growth effect of unemployment insurance",
    "growth:age_legal": "Growth effect of the pension age",
    "growth:smic_rgdu_slope": "Growth effect of the minimum-wage relief redesign",
    "growth:logement_offre_plu": "Growth effect of housing",
    "growth:energie_deregulation": "Growth effect of energy and industrial permits",
    "growth:immigration_selection": "Growth effect of skilled immigration",
    "growth:services_concurrence": "Growth effect of competition in services",
    "growth:emploi_jeunes": "Growth effect of work under 25",
    "jobs:tva_normal": "Response of jobs to VAT",
    "vat_leakage": "VAT lost to fraud",
    "vat_indexation": "VAT paid back through indexed benefits",
    "profit_shifting": "Profits moved across borders",
    "profit_return": "Profits that come back after a cut",
    "pension_age_leakage": "Pension savings paid as other benefits",
}

# Recessions. Frequency: AFSE's dating committee counts five since 1970 (press release of 10 June 2021,
# read), so 5 in the 56 years 1970-2025. Depth: fall of the output gap (GDP against its trend) from the last
# year before to the lowest of the next two; our calculation on the OECD's yearly series (Economic
# Outlook, FRA.GAP.A, read on 27 December 2026), which starts in 1985: 3.0 in 1992-93, 4.7 in 2008-09, 9.0 in
# 2020. 1980: 2.8, against the trend of the five years before (Eurostat nama_10_gdp). 1974-75: no yearly
# series read; taken as deep as 2008-09 (assumption).
RECESSION_FREQUENCY = 5 / 56
RECESSION_DEPTHS_PCT: tuple[float, ...] = (4.7, 2.8, 3.0, 4.7, 9.0)
# Share of the gap left a year later: the model's own value for demand (0.7). In the OECD's series, the year
# after the lowest point keeps 0.69 of the fall on average (0.85, 0.78 and 0.45).
RECESSION_FADE = shared_value("dem.lambda")
# In that series the gap is -0.07 % of GDP on average in 1985-2025: recessions are made up for by years above
# trend. So the draws add the same number to every year, which brings their average back to that.
AVERAGE_GAP_PCT = 0.07
# Public balance lost per point of GDP lost to a recession: 4.4 / 4.7 in 2009 and 6.5 / 9.0 in 2020 (Eurostat
# gov_10dd_edpt1), average 0.83. More than the model's usual 0.60, because it includes emergency support.
RECESSION_BALANCE_COST = 0.83
# Ordinary budget surprises: the balance moves for reasons other than the business cycle. Our calculation
# on 1995-2025 (Eurostat balance less 0.60 times the OECD gap): 80 % of a deviation is left a year later;
# yearly changes have a standard deviation of 0.68 point, leaving out 2009-10 and 2020-21, which are
# counted as recessions. Average zero.
BUDGET_SHOCK_PTS = 0.68
BUDGET_SHOCK_FADE = 0.8
FIRST_SHOCK_YEAR = 2027  # 2026 is almost over

# COR, June 2026, table 1.2: real GDP growth, yearly averages, reference case (data file read)
# Fall in education spending as there are fewer pupils, not in the path without reform: European
# Commission, Debt Sustainability Monitor 2025, table for France: 0.5 % of GDP by 2036 (read)
EDUCATION_FALL_PTS_A_YEAR, EDUCATION_FALL_MAX_PTS = 0.05, 0.5
COR_GROWTH_PCT: tuple[tuple[int, int, float], ...] = ((2034, 2044, 0.81), (2045, 2056, 0.35))


@dataclass(frozen=True)
class Setting:
    """One way of drawing the inputs. The default is the main result; others test one choice each."""

    dependence: Dependence = "source"
    cor_growth: bool = False  # trend growth slows as in the COR's reference case
    savings_fixed: float | None = None  # same share of the savings in every draw
    rate_range: tuple[float, float, float] | None = None
    rate_shift: float = 0.0  # points added to every rate
    rates_follow_growth: bool = False  # one point more growth, one point more interest
    four_productivities: bool = False  # 0.4, 0.7, 1.0 and 1.3, equally likely
    recessions: bool = True
    good_years: bool = True  # years above trend make up for recessions, as in the past
    recession_scar: float = 0.0  # share of each recession's loss that never comes back
    recession_cost: float = RECESSION_BALANCE_COST  # public balance per point of GDP lost
    good_year_gain: float = EPS_DEMAND  # and per point of GDP above trend
    budget_shocks: bool = True
    education_fall: bool = False  # fewer pupils, less spending, as the Commission expects


MAIN = Setting()


def two_piece(z: np.ndarray, low: float, central: float, high: float) -> np.ndarray:
    """Standard normal draw to value: ``low``, ``central`` and ``high`` are the 10th, 50th and 90th
    percentiles."""
    return central + np.where(z < 0.0, central - low, high - central) * z / Z90


@dataclass(frozen=True)
class Draws:
    """``values[item]``: one number per draw. ``gap_pct`` and ``scar_pct``: GDP lost to recessions, by draw
    and year. ``boost_pct``: GDP above trend in ordinary years, by year (the same in every draw).
    ``budget_pts``: ordinary surprises on the public balance, % of GDP.
    ``setting``: how they were drawn."""

    values: dict[str, np.ndarray]
    gap_pct: np.ndarray
    scar_pct: np.ndarray
    boost_pct: np.ndarray
    budget_pts: np.ndarray
    setting: Setting = MAIN

    def __len__(self) -> int:
        return len(self.gap_pct)

    def head(self, n: int) -> Draws:
        """The first ``n`` draws."""
        return replace(
            self,
            values={k: v[:n] for k, v in self.values.items()},
            gap_pct=self.gap_pct[:n],
            scar_pct=self.scar_pct[:n],
            budget_pts=self.budget_pts[:n],
        )

    def factors(self, until: int = END_YEAR) -> dict[str, np.ndarray]:
        """One series per separate source of uncertainty (first item of each), for ``importance``.
        Recessions: GDP lost, added up over the years to ``until``."""
        out: dict[str, np.ndarray] = {}
        for item in ITEMS:
            out.setdefault(item.factor, self.values[item.id])
        lost = self.gap_pct + self.scar_pct
        out["recessions"] = lost[:, : until - START_YEAR + 1].sum(axis=1)
        out["budget_shocks"] = self.budget_pts[:, : until - START_YEAR + 1].sum(axis=1)
        return out


def make_draws(n: int = N_DRAWS, seed: int = SEED, setting: Setting = MAIN) -> Draws:
    """Settings share the same random numbers, so they differ only by what they change."""
    rng = np.random.default_rng(seed)
    # Items added after the first publication have their own numbers, so that the others keep theirs
    added = np.random.default_rng([seed, 1])
    own = {i.id: (added if i.id in _ADDED else rng).standard_normal(n) for i in ITEMS}
    luck = rng.standard_normal(n)
    starts = rng.random((n, N_YEARS)) < RECESSION_FREQUENCY
    depths = rng.choice(RECESSION_DEPTHS_PCT, size=(n, N_YEARS))
    pick = rng.integers(0, 4, size=n)
    surprises = BUDGET_SHOCK_PTS * rng.standard_normal((n, N_YEARS))

    first_of_factor: dict[str, str] = {}
    values: dict[str, np.ndarray] = {}
    for item in ITEMS:
        if setting.dependence == "independent":
            z = own[item.id]
        elif setting.dependence == "common" and item.good:
            z = item.good * luck
        else:
            z = own[first_of_factor.setdefault(item.factor, item.id)]
        z = np.clip(z, -Z_LIMIT, Z_LIMIT)
        low, central, high = item.low, item.central, item.high
        if item.id == "new_debt_rate" and setting.rate_range is not None:
            low, central, high = setting.rate_range
        values[item.id] = np.clip(two_piece(z, low, central, high), item.floor, item.ceiling)

    if setting.four_productivities:
        values["productivity"] = np.array([0.4, 0.7, 1.0, 1.3])[pick]
    if setting.savings_fixed is not None:
        values["savings_share"] = np.full(n, setting.savings_fixed)
    rate = values["new_debt_rate"] + setting.rate_shift
    if setting.rates_follow_growth:
        rate = rate + values["productivity"] - ITEM_BY_ID["productivity"].central
    values["new_debt_rate"] = np.maximum(rate, 0.0)

    gap, scar = np.zeros((n, N_YEARS)), np.zeros((n, N_YEARS))
    if setting.recessions:
        for t in range(FIRST_SHOCK_YEAR - START_YEAR, N_YEARS):
            loss = np.where(starts[:, t], depths[:, t], 0.0)
            gap[:, t] = RECESSION_FADE * gap[:, t - 1] + (1.0 - setting.recession_scar) * loss
            scar[:, t] = scar[:, t - 1] + setting.recession_scar * loss
    boost = np.zeros(N_YEARS)
    if setting.recessions and setting.good_years:
        boost = np.maximum(
            0.0, expected_gap_pct() * (1.0 - setting.recession_scar) - AVERAGE_GAP_PCT
        )
    budget = np.zeros((n, N_YEARS))
    if setting.budget_shocks:
        for t in range(FIRST_SHOCK_YEAR - START_YEAR, N_YEARS):
            budget[:, t] = BUDGET_SHOCK_FADE * budget[:, t - 1] + surprises[:, t]
    return Draws(values, gap, scar, boost, budget, setting)


def expected_gap_pct() -> np.ndarray:
    """Average GDP lost to recessions in each year, over all possible draws."""
    out = np.zeros(N_YEARS)
    for t in range(FIRST_SHOCK_YEAR - START_YEAR, N_YEARS):
        out[t] = RECESSION_FADE * out[t - 1] + RECESSION_FREQUENCY * np.mean(RECESSION_DEPTHS_PCT)
    return out


def central_draw(*, savings_share: float = 1.0) -> Draws:
    """One draw with every input at its central value and no recession: the published central run."""
    values = {i.id: np.array([i.central]) for i in ITEMS}
    values["savings_share"] = np.array([savings_share])
    none = np.zeros((1, N_YEARS))
    return Draws(values, none, none, np.zeros(N_YEARS), none)


# ---------------------------------------------------------------------------------------------
# 2. One draw applied to the model
# ---------------------------------------------------------------------------------------------
def _cor_pensions_pct(year: int, productivity: float) -> float:
    """Pension spending, % of GDP: the COR's reference case and its two variants, joined by lines."""
    entry = shared_assumptions()["parametres"]["ref.derive.a_retraites"]
    faster, middle, slower = (entry[k][str(year)] for k in ("low", "value", "high"))
    if productivity >= 0.7:
        return middle + (productivity - 0.7) / 0.3 * (faster - middle)
    return middle + (0.7 - productivity) / 0.3 * (slower - middle)


def education_fall_pts(year: int) -> float:
    return min(EDUCATION_FALL_MAX_PTS, EDUCATION_FALL_PTS_A_YEAR * max(0, year - 2027))


def world_paths(draws: Draws, k: int) -> dict[str, dict[int, float]]:
    """GDP (current euros) and primary balance (% of GDP) without reform, for draw ``k``."""
    gdp0, balance0 = shared_reference("pib_md"), shared_reference("solde_primaire_pct")
    v = {i.id: float(draws.values[i.id][k]) for i in WORLD}
    productivity = v["productivity"]
    extra_growth = productivity - ITEM_BY_ID["productivity"].central
    health = v["health_ageing"] - ITEM_BY_ID["health_ageing"].central
    other = v["other_spending"] - ITEM_BY_ID["other_spending"].central
    # Thresholds lag behind real pay: no lag without growth in productivity
    faster = productivity / ITEM_BY_ID["productivity"].central
    receipts = v["tax_thresholds"] * faster - ITEM_BY_ID["tax_thresholds"].central
    usual_growth = shared_value("macro.g.potentielle")
    trend = gdp0[START_YEAR]
    gdp, balance = {}, {}
    for t, year in enumerate(YEARS.tolist()):
        pct = balance0[year]
        if t:
            growth = gdp0[year] / gdp0[year - 1] - 1.0
            if year >= 2028:
                growth += extra_growth / 100.0
                pct -= (health + other - receipts) * (year - 2028)
                pct -= _cor_pensions_pct(year, productivity) - _cor_pensions_pct(year, 0.7)
                if draws.setting.education_fall:
                    pct += education_fall_pts(year)
                if draws.setting.cor_growth:
                    for first, last, cor in COR_GROWTH_PCT:
                        if first <= year <= last:
                            growth += (cor - usual_growth) / 100.0
            trend *= 1.0 + growth
        gap, scar = float(draws.gap_pct[k, t]), float(draws.scar_pct[k, t])
        boost = float(draws.boost_pct[t])
        left = 1.0 - (gap + scar - boost) / 100.0
        gdp[year] = trend * left
        cycle = draws.setting.recession_cost * gap - draws.setting.good_year_gain * boost
        lost = cycle + v["tax_take"] * scar - float(draws.budget_pts[k, t])
        balance[year] = (pct - lost) / left
    return {"pib_md": gdp, "solde_primaire_pct": balance}


@contextmanager
def applied(draws: Draws, k: int) -> Iterator[None]:
    """Give the model the values of draw ``k``, and put the usual ones back afterwards.

    Any code that calls the model can run inside, the household loop included. Not for threads: the
    parameters are shared by the whole process."""
    v = {name: float(x[k]) for name, x in draws.values.items()}
    growth = {lever: (v[f"growth:{lever}"],) * 3 for lever in GROWTH_EFFECT_RANGES}
    jobs = {lever: (v[f"jobs:{lever}"],) * 3 for lever in JOBS_EFFECT_RANGES}
    taxes = {
        kind: p
        if kind == "csg"
        else replace(
            p,
            # Base broadening leaks a little more than the standard rate: same gap as usual
            leakage_share=p.leakage_share + v["vat_leakage"] - ITEM_BY_ID["vat_leakage"].central,
            indexation_clawback_share=v["vat_indexation"],
        )
        for kind, p in tax_financing.TAX_FINANCING.items()
    }
    slopes = risk_premium.SLOPE_BP_PER_PT | {
        "centrale": v["premium_slope"],
        "panique": v["premium_slope"],
    }
    paths = world_paths(draws, k)
    changes: list[tuple[Any, str, Any]] = [
        (growth_effects, "GROWTH_EFFECT_RANGES", growth),
        (growth_effects, "JOBS_EFFECT_RANGES", jobs),
        (tax_financing, "GROWTH_EFFECT_RANGES", growth),
        (tax_financing, "JOBS_EFFECT_RANGES", jobs),
        (tax_financing, "TAX_FINANCING", taxes),
        (profit_shifting, "PROFIT_SHIFTING_SHARE_AT_TODAY_RATE", v["profit_shifting"]),
        (profit_shifting, "PROFIT_RETURN_ASYMMETRY", v["profit_return"]),
        (risk_premium, "SLOPE_BP_PER_PT", slopes),
        (apu_e1_e12, "EPS_OFFRE", v["tax_take"]),
        (simulator, "FISCAL_MULTIPLIER", v["multiplier"]),
        (simulator, "AGE_EROSION_SHARE", v["pension_age_leakage"]),
        (reference_path, "shared_reference", paths.__getitem__),
    ]
    usual = [(module, name, getattr(module, name)) for module, name, _ in changes]
    try:
        for module, name, value in changes:
            setattr(module, name, value)
        yield
    finally:
        for module, name, value in usual:
            setattr(module, name, value)


def request_for(
    levers: Mapping[str, float],
    financement: Mapping[str, FinancementMode],
    draws: Draws,
    k: int,
) -> SimulationRequest:
    return SimulationRequest(
        levers=dict(levers),
        financement=dict(financement),
        tier3_haircut=float(draws.values["savings_share"][k]),
        base_rate=float(draws.values["new_debt_rate"][k]) / 100.0,
    )


@dataclass(frozen=True)
class Outcome:
    """Results of one package, one line per draw and one column per year."""

    debt_pct: np.ndarray
    balance_pct: np.ndarray
    gdp_md: np.ndarray
    stabilised: np.ndarray
    crisis_year: np.ndarray  # NEVER if none
    crisis_year_if_panic: np.ndarray
    demand_pct: np.ndarray  # passing effect of the package on GDP
    jobs_pct: (
        np.ndarray
    )  # lasting effect on jobs in 2040, legal age aside (see employment_rate_2040)


def first_draws(out: Outcome, n: int) -> Outcome:
    return Outcome(**{f.name: getattr(out, f.name)[:n] for f in fields(out)})


def run_draws(
    levers: Mapping[str, float],
    financement: Mapping[str, FinancementMode],
    draws: Draws,
    *,
    households: HouseholdFeedback = NO_FEEDBACK,
) -> Outcome:
    """The public accounts for every draw. ``households``: what the household loop found
    (``dynamic/``), kept the same in every draw."""
    n = len(draws)
    debt, balance, gdp, demand = (np.empty((n, N_YEARS)) for _ in range(4))
    stabilised = np.empty(n, dtype=bool)
    crisis, panic, jobs = np.empty(n, dtype=int), np.empty(n, dtype=int), np.empty(n)
    for k in range(n):
        with applied(draws, k):
            res = run_simulation(
                request_for(levers, financement, draws, k),
                households=households,
                age_panel=False,
            )
            insurance = growth_effects.growth_effects_pct(levers, "central")[
                "travail_assurance_chomage"
            ]
        for i, row in enumerate(res.apu_rows):
            debt[k, i], balance[k, i] = row.debt_pct_gdp, row.maastricht_balance_pct_gdp
            gdp[k, i], demand[k, i] = row.gdp_md, row.yd_pct
        stabilised[k] = res.is_solvent_2056
        crisis[k] = res.restructuring.year if res.restructuring else NEVER
        panic[k] = res.restructuring_if_panic.year if res.restructuring_if_panic else NEVER
        labour = res.supply_by_year_pct[growth_effects.JOBS_CHANNEL][2040 - START_YEAR]
        jobs[k] = (labour + insurance) / shared_value("emploi.productivite_retour")
    return Outcome(debt, balance, gdp, stabilised, crisis, panic, demand, jobs)


# ---------------------------------------------------------------------------------------------
# 3. Measurable goals
# ---------------------------------------------------------------------------------------------
# Eurostat, read on 27 December 2026: GDP per head in 2025, purchasing power standards (nama_10_pc);
# people in national accounts (nama_10_pe); employment rate at 20-64 (lfsi_emp_a).
GDP_PER_HEAD_PPS_2025 = {"FR": 40_716.0, "DE": 48_622.0}
POPULATION_2025 = 68_998_000.0
EMPLOYMENT_RATE_2025 = {"FR": 75.4, "DE": 81.1}
EMPLOYMENT_TARGET_EU = 78.0
# COR, June 2026, figure 1.12: employment rate at 15-64 in the reference case, 2040 over 2025
COR_EMPLOYMENT_RISE_2040 = 0.71439 / 0.69299
DEBT_END_2025 = shared_value("base.dette.ratio_2025")
DEFICIT_LIMIT = -shared_value("cmp.ue.solde_seuil")
ONE_YEAR_OF_GROWTH = shared_value("macro.g.potentielle")


def real_gdp_index(gdp_md: np.ndarray) -> np.ndarray:
    """Volume of GDP, 2025 = 1. Prices are the same in every draw: those of the path without reform."""
    volume = np.ones(N_YEARS)
    level = 1.0
    for t, year in enumerate(YEARS.tolist()):
        rate = (
            shared_value("macro.g.2026")
            if year == 2026
            else shared_value("macro.g.2027")
            if year == 2027
            else shared_value("macro.g.potentielle")
        )
        level *= 1.0 + rate / 100.0
        volume[t] = level
    path = shared_reference("pib_md")
    prices = np.array([path[y] for y in YEARS.tolist()]) / GDP_2025_MD / volume
    return gdp_md / GDP_2025_MD / prices


def per_head_vs_germany_today(gdp_md: np.ndarray, year: int = 2040) -> np.ndarray:
    """French GDP per head in ``year`` over Germany's in 2025, both at purchasing power (1 = equal)."""
    people = insee_population(year).sum() / POPULATION_2025
    ratio = GDP_PER_HEAD_PPS_2025["FR"] / GDP_PER_HEAD_PPS_2025["DE"]
    return real_gdp_index(gdp_md)[..., year - START_YEAR] / people * ratio


def employment_rate_2040(out: Outcome, draws: Draws) -> np.ndarray:
    """Employment rate at 20-64. Without reform: today's, times the COR's rise at 15-64, at the
    drawn unemployment rate and recessions (Okun: 0.35 point per point of GDP). Jobs kept by a
    legal age above 64 are left out: those people are over 64."""
    t = 2040 - START_YEAR
    slack = shared_value("emploi.kappa") * (
        draws.gap_pct[:, t] - draws.boost_pct[t] - out.demand_pct[:, t]
    )
    unemployed = draws.values["unemployment_2040"] + slack
    usual = ITEM_BY_ID["unemployment_2040"].central
    rate = EMPLOYMENT_RATE_2025["FR"] * COR_EMPLOYMENT_RISE_2040
    return rate * (100.0 - unemployed) / (100.0 - usual) * (1.0 + out.jobs_pct / 100.0)


@dataclass(frozen=True)
class Goal:
    id: str
    label: str
    benchmark: str  # where the threshold comes from
    reached: Callable[[Outcome, Outcome, Draws], np.ndarray] | None  # None: household goals


def _before_crisis(out: Outcome, year: int) -> np.ndarray:
    """After a forced restructuring, debt and balance have no meaning: no goal is reached."""
    return out.crisis_year >= year


def _deficit_goal(year: int) -> Goal:
    def reached(out: Outcome, _ref: Outcome, _draws: Draws) -> np.ndarray:
        return (out.balance_pct[:, year - START_YEAR] >= -DEFICIT_LIMIT) & _before_crisis(out, year)

    return Goal(
        f"deficit_under_3_in_{year}",
        f"Deficit of 3 % of GDP or less in {year}",
        "EU Treaty, Protocol 12 (3 % of GDP)",
        reached,
    )


def _debt_below_today(out: Outcome, _ref: Outcome, _draws: Draws) -> np.ndarray:
    return (out.debt_pct[:, 2040 - START_YEAR] < DEBT_END_2025) & _before_crisis(out, 2040)


def _gdp_gain_2040_pct(out: Outcome, ref: Outcome) -> np.ndarray:
    t = 2040 - START_YEAR
    return 100.0 * (out.gdp_md[:, t] / ref.gdp_md[:, t] - 1.0)


GOALS: tuple[Goal, ...] = (
    Goal(
        "debt_stabilised",
        "Debt stabilised or falling in 2056",
        "The Atlas's definition: deficit of 3 % or less in 2056, debt at most 0.5 point above its "
        "2051 level, no restructuring",
        lambda out, _ref, _draws: out.stabilised,
    ),
    Goal(
        "no_restructuring",
        "Debt never restructured by 2056",
        "docs/RISK_PREMIUM.md: debt above 250 % of GDP or new debt at 14.5 % (limits chosen, not "
        "estimated)",
        lambda out, _ref, _draws: out.crisis_year == NEVER,
    ),
    Goal(
        "no_restructuring_if_panic",
        "The same, if markets panic above 150 % of GDP",
        "docs/RISK_PREMIUM.md, preset panique (chosen, not estimated)",
        lambda out, _ref, _draws: out.crisis_year_if_panic == NEVER,
    ),
    Goal(
        "debt_below_today_2040",
        "Debt in 2040 below its end-2025 level",
        "115.7 % of GDP, Insee, 29 May 2026",
        _debt_below_today,
    ),
    _deficit_goal(2030),
    _deficit_goal(2040),
    _deficit_goal(2056),
    Goal(
        "gdp_gain_2040",
        "GDP per head in 2040 above no reform",
        "Any gain. Same population with and without reform",
        lambda out, ref, _draws: _gdp_gain_2040_pct(out, ref) > 0.0,
    ),
    Goal(
        "gdp_gain_2040_one_year",
        "GDP per head in 2040 above no reform by a year of growth or more",
        "1.05 %, the model's trend growth in one year (our choice of threshold)",
        lambda out, ref, _draws: _gdp_gain_2040_pct(out, ref) >= ONE_YEAR_OF_GROWTH,
    ),
    Goal(
        "germany_today_2040",
        "GDP per head in 2040 at Germany's level of 2025",
        "Eurostat nama_10_pc, 2025, at purchasing power: Germany 48,622, France 40,716",
        lambda out, _ref, _draws: per_head_vs_germany_today(out.gdp_md) >= 1.0,
    ),
    Goal(
        "employment_78_2040",
        "Employment rate at 20-64 of 78 % or more in 2040",
        "EU target for 2030 (European Commission, 17 June 2022, page read)",
        lambda out, _ref, draws: employment_rate_2040(out, draws) >= EMPLOYMENT_TARGET_EU,
    ),
    Goal(
        "employment_germany_2040",
        "Employment rate at 20-64 in 2040 at Germany's level of 2025",
        "81.1 %, Eurostat lfsi_emp_a",
        lambda out, _ref, draws: employment_rate_2040(out, draws) >= EMPLOYMENT_RATE_2025["DE"],
    ),
)


def stabilised_in(out: Outcome, year: int) -> np.ndarray:
    """The Atlas's definition (deficit of 3 % or less, debt at most 0.5 point above its level five
    years before, no restructuring), at an earlier date than 2056."""
    t = year - START_YEAR
    return (
        (out.crisis_year > year)
        & (out.balance_pct[:, t] >= -DEFICIT_LIMIT)
        & (out.debt_pct[:, t] <= out.debt_pct[:, t - 5] + 0.5)
    )


def debt_below_2026_in(out: Outcome, year: int) -> np.ndarray:
    return (out.crisis_year > year) & (out.debt_pct[:, year - START_YEAR] < out.debt_pct[:, 0])


# To be filled by the household loop (dynamic/): see ``HouseholdDraws``.
HOUSEHOLD_GOALS: tuple[Goal, ...] = (
    Goal(
        "median_income_2040",
        "Median living standard in 2040 above no reform",
        "Any gain; from the household simulation",
        None,
    ),
    Goal(
        "poverty_2040",
        "Poverty rate in 2040 no higher than without reform",
        "60 % of the median, Insee's definition; from the household simulation",
        None,
    ),
)


@dataclass(frozen=True)
class HouseholdDraws:
    """What the household loop supplies for one package. It is far slower than the accounts, so it may use
    only some draws: run it inside ``applied(draws, k)`` for each ``k`` in ``draw_ids``."""

    draw_ids: Sequence[int]
    median_income_change_2040_pct: np.ndarray
    poverty_change_2040_pts: np.ndarray

    def reached(self, goal_id: str) -> np.ndarray:
        if goal_id == "median_income_2040":
            return np.asarray(self.median_income_change_2040_pct) > 0.0
        if goal_id == "poverty_2040":
            return np.asarray(self.poverty_change_2040_pts) <= 0.0
        raise KeyError(goal_id)


# ---------------------------------------------------------------------------------------------
# 4. Summaries
# ---------------------------------------------------------------------------------------------
PERCENTILES = (5, 25, 50, 75, 95)


def percentiles(values: np.ndarray) -> list[float | None]:
    """5/25/50/75/95. None where that share of the draws has already been through a restructuring."""
    ordered = np.quantile(values, [p / 100 for p in PERCENTILES], method="inverted_cdf")
    return [round(float(x), 2) if np.isfinite(x) else None for x in ordered]


def _until_crisis(out: Outcome, values: np.ndarray, after: float) -> np.ndarray:
    return np.where(out.crisis_year[:, None] >= YEARS[None, :], values, after)


def fans(out: Outcome, ref: Outcome) -> dict[str, list[list[float | None]]]:
    """By year. After a restructuring, debt counts as higher, and the balance as worse, than any other."""
    series = {
        "debt_pct_gdp": _until_crisis(out, out.debt_pct, np.inf),
        "balance_pct_gdp": _until_crisis(out, out.balance_pct, -np.inf),
        "gdp_vs_no_reform_pct": 100.0 * (out.gdp_md / ref.gdp_md - 1.0),
        "real_gdp_2025_100": 100.0 * real_gdp_index(out.gdp_md),
    }
    return {name: [percentiles(x[:, t]) for t in range(N_YEARS)] for name, x in series.items()}


def _ranks(x: np.ndarray) -> np.ndarray:
    """Ranks, ties given their average."""
    _, inverse, counts = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(counts) - (counts - 1) / 2.0)[inverse]


def rank_correlation(x: np.ndarray, y: np.ndarray) -> float:
    a, b = _ranks(x), _ranks(y)
    if a.std() < 1e-12 or b.std() < 1e-12:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def importance(
    draws: Draws, outcome: np.ndarray, *, until: int = END_YEAR, top: int = 5
) -> list[dict[str, float | str]]:
    """The inputs that move ``outcome`` most, by rank correlation. ``share_pct``: its square, as a share of
    the sum of squares; close to a share of the variance when inputs are drawn separately."""
    found = {f: rank_correlation(x, outcome) for f, x in draws.factors(until).items()}
    total = sum(r * r for r in found.values()) or 1.0
    ordered = sorted(found.items(), key=lambda kv: -abs(kv[1]))[:top]
    return [
        {"input": f, "rank_correlation": round(r, 2), "share_pct": round(100.0 * r * r / total, 1)}
        for f, r in ordered
    ]


def probabilities(
    out: Outcome, ref: Outcome, draws: Draws, household: HouseholdDraws | None = None
) -> dict[str, float | None]:
    """Share of the draws, in %, where each goal is reached. None: not supplied yet."""
    found: dict[str, float | None] = {
        g.id: round(100.0 * float(np.mean(g.reached(out, ref, draws))), 1)
        for g in GOALS
        if g.reached is not None
    }
    for g in HOUSEHOLD_GOALS:
        found[g.id] = (
            None if household is None else round(100.0 * float(np.mean(household.reached(g.id))), 1)
        )
    return found


def with_factor_at(draws: Draws, factor: str, end: Literal["low", "high"]) -> Draws:
    """The same draws, with one source of uncertainty held at its 10th or 90th percentile."""
    values = dict(draws.values)
    for item in ITEMS:
        if item.factor == factor:
            values[item.id] = np.full(len(draws), item.low if end == "low" else item.high)
    return replace(draws, values=values)


def around_percentile(series: np.ndarray, percent: float, width: float = 5.0) -> np.ndarray:
    """Draws whose ``series`` lies within ``width`` points of a percentile (for sources of uncertainty
    that are whole paths, like recessions, and cannot be held at one value)."""
    rank = 100.0 * (_ranks(series) - 0.5) / len(series)
    return np.abs(rank - percent) <= width


@dataclass(frozen=True)
class Study:
    """Every package under one setting, each measured against no reform with the same draws."""

    draws: Draws
    outcomes: dict[str, Outcome] = field(default_factory=dict)

    @property
    def reference(self) -> Outcome:
        return self.outcomes["statu_quo"]


def run_study(
    n: int = N_DRAWS,
    setting: Setting = MAIN,
    *,
    seed: int = SEED,
    out_of: int | None = None,
    households: Mapping[str, HouseholdFeedback] | None = None,
    presets: Sequence[str] | None = None,
) -> Study:
    """``households``: feedback of the household loop, by package; the published one by default.
    ``presets``: only these packages; no reform is always included.
    ``out_of``: take the first ``n`` of that many draws, to compare draw by draw with a larger study."""
    draws = make_draws(out_of or n, seed, setting).head(n)
    feedback = {p.id: published(p.id) for p in PRESETS} if households is None else households
    return Study(
        draws,
        {
            p.id: run_draws(
                p.levers, p.financement, draws, households=feedback.get(p.id, NO_FEEDBACK)
            )
            for p in PRESETS
            if presets is None or p.id == "statu_quo" or p.id in presets
        },
    )
