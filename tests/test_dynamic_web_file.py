"""web/public/data/dynamic.json, when it is there, holds what the page « Les ménages » draws."""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "web/public/data/dynamic.json"
PAGE = ROOT / "web/src/components/households/data.js"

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
                for row in result["by_tenth"]:
                    assert set(row["parts_pct"]) <= known, where
                    change = 100 * (row["income"] / row["income_ref"] - 1)
                    assert row["change_pct"] == pytest.approx(change, abs=0.06), where


def test_typical_households_have_every_package(data):
    for case in data["cases"]:
        assert set(case["by_scenario"]) == set(data["scenarios"]), case["id"]
