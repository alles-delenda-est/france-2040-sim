"""One debt figure on the whole Atlas: the accounts read what households send back (docs/DYNAMIC.md)."""

import json
from pathlib import Path

import pytest

from france_2040.config import BANDS
from france_2040.macro.household_feedback import FEEDBACK_FILE, NO_FEEDBACK, feedback_key, published
from france_2040.presets import PRESETS

DATA = Path(__file__).resolve().parents[1] / "web/public/data"
REFORMS = [p for p in PRESETS if p.levers]


def test_the_file_covers_every_run_of_the_export_and_the_current_packages():
    """If this fails: run ``python -m france_2040.dynamic.cli`` again, then the export."""
    saved = json.loads(FEEDBACK_FILE.read_text("utf-8"))
    assert saved["levers"] == {p.id: p.levers for p in REFORMS}
    expected = {
        feedback_key(p.id, band, floor=floor, indexed=indexed)
        for p in REFORMS
        for band, floor in (*((b, False) for b in BANDS), ("prudent", True))
        for indexed in (True, False)
    }
    assert set(saved["packages"]) == expected
    for key in saved["packages"].values():
        assert len(key["growth_receipts_md"]) == 31
        assert all(len(v) == 31 for v in key["yield_ratio"].values())


def test_no_reform_sends_nothing_back():
    assert published("statu_quo", "ambitious") is NO_FEEDBACK
    assert published(REFORMS[0].id, "central", floor=True) == published(
        REFORMS[0].id, "prudent", floor=True
    )


@pytest.mark.parametrize("preset", [p.id for p in PRESETS])
def test_the_charts_and_the_household_section_show_the_same_debt(preset):
    charts = json.loads((DATA / "atlas-export.json").read_text("utf-8"))["scenarios"][preset]
    linked = json.loads((DATA / "dynamic.json").read_text("utf-8"))["scenarios"][preset]
    for band in BANDS:
        rows = {r["year"]: r["debt_pct_gdp"] for r in charts["bands"][band]["apu_rows"]}
        for r in linked["bands"][band]["path"]:
            if r["valid"] and rows[r["year"]] is not None:
                # The debt of the mean of the draws, against the mean of their debts
                assert rows[r["year"]] == pytest.approx(r["debt_pct_gdp"], abs=0.3), r["year"]
