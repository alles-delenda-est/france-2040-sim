"""Download the Eurostat series behind ``macro/crisis_cost.py`` and write one small JSON file.

    python tools/import_crisis_data.py src/france_2040/data/crisis-indicators.json

Open data (Eurostat dissemination API). Nothing is estimated here: only sums, deflation by the
consumer price index (HICP) and division by the number of jobs, pensioners or children.
"""

from __future__ import annotations

import json
import sys
import urllib.request
from datetime import date

API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
COUNTRIES = ("EL", "ES", "IE", "PT", "IT", "CY", "FR", "DE")
FIRST, LAST = 2007, 2024
DECILES = tuple(f"D{i}" for i in range(1, 11))

QUERIES = {
    "gdp": "nama_10_gdp?unit=CLV15_MEUR&na_item=B1GQ",
    "gdp_nominal": "nama_10_gdp?unit=CP_MEUR&na_item=B1GQ",
    "jobs": "nama_10_a10_e?unit=THS_PER&na_item=EMP_DC&nace_r2=TOTAL",
    "employees": "nama_10_a10_e?unit=THS_PER&na_item=SAL_DC&nace_r2=TOTAL",
    "compensation": "nama_10_a10?unit=CP_MEUR&na_item=D1&nace_r2=TOTAL",
    "prices": "prc_hicp_aind?unit=INX_A_AVG&coicop=CP00",
    "pensions": "spr_exp_pens?unit=MIO_EUR&spdepb=TOTAL&spdepm=TOTAL",
    "pensioners": "spr_pns_ben?sex=T&spdepb=TOTAL&spdepm=TOTAL",
    "family_benefits": "spr_exp_func?unit=MIO_EUR&spfunc=FAM",
    "children": "demo_pjanbroad?sex=T&age=Y_LT15",
    "mean_income": "ilc_di03?unit=EUR&age=TOTAL&sex=T&statinfo=MEAN_EI",
    "median_income_65": "ilc_di03?unit=EUR&age=Y_GE65&sex=T&statinfo=MED_EI",
    "decile_share": "ilc_di01?unit=EUR&statinfo=SHARE&"
    + "&".join(f"quant_inc={d}" for d in DECILES),
    "poverty": "ilc_li02?unit=PC&age=TOTAL&sex=T&statinfo=MED_EI&rskpovth=B_60",
    "poverty_2008_line": "ilc_li22b?unit=PC&age=TOTAL&sex=T",
    "debt_pct_gdp": "gov_10dd_edpt1?unit=PC_GDP&sector=S13&na_item=GD",
    "balance_pct_gdp": "gov_10dd_edpt1?unit=PC_GDP&sector=S13&na_item=B9",
    "interest": "gov_10a_main?unit=MIO_EUR&sector=S13&na_item=D41PAY",
}


def fetch(query: str) -> dict[tuple[str, ...], float]:
    """Values by (other dimension if it varies, country, year)."""
    geo = "&".join(f"geo={c}" for c in COUNTRIES)
    url = f"{API}{query}&{geo}&sinceTimePeriod={FIRST}"
    with urllib.request.urlopen(url, timeout=90) as answer:
        table = json.load(answer)
    labels = []
    for name in table["id"]:
        index = table["dimension"][name]["category"]["index"]
        labels.append(sorted(index, key=index.get))
    out = {}
    for position, value in table["value"].items():
        rest, cell = int(position), []
        for size, names in zip(reversed(table["size"]), reversed(labels), strict=True):
            rest, i = divmod(rest, size)
            cell.append(names[i])
        cell.reverse()
        varying = [c for c, size in zip(cell, table["size"], strict=True) if size > 1]
        out[tuple(varying)] = value
    return out


def main(path: str) -> None:
    raw = {name: fetch(query) for name, query in QUERIES.items()}

    def value(name: str, *cell: object) -> float | None:
        return raw[name].get(tuple(str(c) for c in cell))

    def ratio(country: str, year: int, top: str, *below: str) -> float | None:
        result = value(top, country, year)
        for name in below:
            divisor = value(name, country, year)
            if result is None or not divisor:
                return None
            result /= divisor
        return result

    countries: dict[str, dict[str, dict[str, object]]] = {}
    for c in COUNTRIES:
        rows = {}
        for y in range(FIRST, LAST + 1):
            balance, interest = (
                value("balance_pct_gdp", c, y),
                ratio(c, y, "interest", "gdp_nominal"),
            )
            # The survey of year y + 1 asks for the income of year y
            shares = [value("decile_share", d, c, y + 1) for d in DECILES]
            mean, prices = value("mean_income", c, y + 1), value("prices", c, y)
            old = value("median_income_65", c, y + 1)
            deciles = None
            if mean and prices and None not in shares:
                deciles = [round(s * mean / prices, 3) for s in shares]
            row = {
                "gdp": value("gdp", c, y),
                "jobs": value("jobs", c, y),
                "real_wage": ratio(c, y, "compensation", "employees", "prices"),
                "pension": ratio(c, y, "pensions", "pensioners", "prices"),
                "benefits": ratio(c, y, "family_benefits", "children", "prices"),
                "income_65": old / prices if old and prices else None,
                "decile_income": deciles,
                "poverty_pct": value("poverty", c, y + 1),
                "poverty_2008_line_pct": value("poverty_2008_line", c, y + 1),
                "debt_pct_gdp": value("debt_pct_gdp", c, y),
                "primary_balance_pct_gdp": None
                if balance is None or interest is None
                else round(balance + 100 * interest, 2),
            }
            rows[str(y)] = {
                k: float(f"{v:.6g}") if isinstance(v, float) else v for k, v in row.items()
            }
        countries[c] = rows
    out = {
        "source": "Eurostat, dissemination API",
        "downloaded": date.today().isoformat(),
        "tables": QUERIES,
        "notes": "real_wage: compensation per employee / HICP. pension: spending on all pensions "
        "per pensioner / HICP. benefits: family benefits per child under 15 / HICP. "
        "income_65: median equivalised income of people aged 65 or over / HICP, by income year. "
        "decile_income: share of the tenth x mean equivalised income / HICP, by income year "
        "(survey year - 1). Units do not matter: only ratios between years are used.",
        "countries": countries,
    }
    with open(path, "w", encoding="utf-8") as file:
        json.dump(out, file, ensure_ascii=False, indent=1)
        file.write("\n")


if __name__ == "__main__":
    main(sys.argv[1])
