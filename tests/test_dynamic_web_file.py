"""web/public/data/dynamic.json, when it is there, holds what the page « Les ménages » draws."""

import json
import re
from pathlib import Path

import pytest

from france_2040.presets import PRESETS

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "web/public/data/dynamic.json"
PAGE = ROOT / "web/src/components/households/data.js"

EFFORT = ("households", "services", "companies", "other")  # as in EffortBars.jsx

pytestmark = pytest.mark.skipif(not FILE.exists(), reason="dynamic.json is not built")


@pytest.fixture(scope="module")
def data() -> dict:
    return json.loads(FILE.read_text("utf-8"))


def test_not_the_mock_file(data):
    assert "FICTI" not in json.dumps(data, ensure_ascii=False).upper()


def test_every_package_of_the_atlas_and_every_band(data):
    atlas = json.loads((ROOT / "web/public/data/atlas-export.json").read_text("utf-8"))
    assert set(data["scenarios"]) == set(atlas["scenarios"])
    for name, scenario in data["scenarios"].items():
        assert set(scenario["bands"]) == {"prudent", "central", "ambitieux"}, name


def test_households_for_every_year_that_can_be_drawn(data):
    known = set(re.findall(r"id: '(\w+)'", PAGE.read_text("utf-8").split("TOP_IDS")[0]))
    tenths = [f"D{i}" for i in range(1, 11)] + ["top_1", "top_0_1"]
    for name, scenario in data["scenarios"].items():
        for band, run in scenario["bands"].items():
            where = f"{name}, {band}"
            assert [r["year"] for r in run["path"]] == data["meta"]["years"], where
            drawn = {r["year"] for r in run["path"] if r["valid"]}
            for year in drawn & set(data["meta"]["eval_years"]):
                result = run["households"][str(year)]
                assert [r["id"] for r in result["by_tenth"]] == tenths, where
                shares = result["gain_pct"] + result["lose_pct"] + result["same_pct"]
                assert shares == pytest.approx(100, abs=0.3), where
                assert {"median", "median_ref", "mean_change_household_eur"} <= set(result), where
                assert {f"poverty_{k}pct" for k in ("", "ref_", "fixed_", "fixed_ref_")} <= set(
                    result
                ), where
                assert all(r["n"] > 0 for r in result["by_age"] + result["by_type"]), where
                effort = result["effort"]
                payers = [effort[f"{k}_md"] for k in EFFORT]
                assert sum(payers) == pytest.approx(effort["total_md"], abs=0.3), where
                for row in result["by_tenth"]:
                    assert set(row["parts_pct"]) <= known, where
                    change = 100 * (row["income"] / row["income_ref"] - 1)
                    assert row["change_pct"] == pytest.approx(change, abs=0.06), where


def test_typical_households_have_every_package(data):
    for case in data["cases"]:
        assert set(case["by_scenario"]) == set(data["scenarios"]), case["id"]


def test_no_reform_changes_nothing(data):
    for band, run in data["scenarios"]["statu_quo"]["bands"].items():
        for year, result in run["households"].items():
            where = f"{band}, {year}"
            assert result["median"] == result["median_ref"], where
            assert result["poverty_fixed_pct"] == result["poverty_fixed_ref_pct"], where
            assert result["mean_change_household_eur"] == 0 == result["effort"]["total_md"], where


def test_the_sentence_on_each_package_covers_all_its_measures():
    text = (PAGE.parent / "PackageWords.jsx").read_text("utf-8")
    for preset in PRESETS:
        missing = [lever for lever in preset.levers if f"levers.{lever} " not in text + " "]
        assert not missing, preset.id


def test_one_household_count():
    """Amounts "per household" use the households of the simulated population."""
    from france_2040.config import HOUSEHOLDS_2026

    path = Path(__file__).resolve().parents[1] / "web/public/data/dynamic.json"
    first = json.loads(path.read_text("utf-8"))["population"][0]
    assert first["year"] == 2026
    assert round(first["households_m"], 2) == round(HOUSEHOLDS_2026 / 1e6, 2)
