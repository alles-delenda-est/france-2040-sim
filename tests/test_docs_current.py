"""The documentation has to follow the model: generated tables, quoted values and links."""

from __future__ import annotations

import json
import re
from dataclasses import asdict
from pathlib import Path

import pytest

from france_2040 import config
from france_2040.doc_tables import DOCS, ROOT, render_tables, update_text
from france_2040.levers import LEVERS
from france_2040.parameters import PARAMETER_CATALOGUE, export_parameter_catalogue
from france_2040.presets import PRESETS
from france_2040.tax_benefit.policyengine_bridge import COVERAGE_NOTE

DECISIONS = json.loads((ROOT / "web/src/decisions.json").read_text("utf-8"))
MARKDOWN = sorted([*(ROOT / "docs").glob("*.md"), ROOT / "README.md", ROOT / "THEORY.MD"])


def _anchors(path: Path) -> set[str]:
    """Heading anchors, as GitHub builds them."""
    heads = re.findall(r"^#+ (.+)$", path.read_text("utf-8"), re.MULTILINE)
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in heads}


@pytest.mark.parametrize("name", DOCS)
def test_generated_tables_match_the_published_export(name):
    text = (ROOT / "docs" / name).read_text("utf-8")
    assert update_text(name, text, render_tables()) == text, (
        f"docs/{name} is out of date: run `python -m france_2040.doc_tables`"
    )


def test_a_misspelt_table_marker_is_reported():
    text = (ROOT / "docs/RISK_PREMIUM.md").read_text("utf-8")
    with pytest.raises(ValueError, match="expected table markers"):
        update_text("RISK_PREMIUM.md", text.replace("table:risk-premium", "table:risk"), {})


def test_published_cards_and_parameters_match_the_code():
    """Texts and bounds too: an edited note only reaches readers once the export is rebuilt."""
    export = json.loads((ROOT / "web/public/data/atlas-export.json").read_text("utf-8"))
    parameters = json.loads(json.dumps(export_parameter_catalogue()))
    levers = json.loads(json.dumps([asdict(lv) | {"tier_badge": lv.tier_badge} for lv in LEVERS]))
    assert export["parameters"] == parameters
    assert export["levers"] == levers
    assert {k: (s["label"], s["tagline"]) for k, s in export["scenarios"].items()} == {
        p.id: (p.label, p.tagline) for p in PRESETS
    }
    microsim = export["scenarios"]["paquet_complet_2040"]["bands"]["central"]["microsim"]
    assert microsim["coverage_note"] == COVERAGE_NOTE


@pytest.mark.parametrize("decision", DECISIONS, ids=lambda d: d["sujet"])
def test_decision_values_match_the_model(decision):
    catalogue = {p.id: p.value for p in PARAMETER_CATALOGUE}
    for pid, value in decision.get("parametres", {}).items():
        assert catalogue[pid] == pytest.approx(value), pid
    for name, value in decision.get("constantes", {}).items():
        assert getattr(config, name) == pytest.approx(value), name
    assert (ROOT / "docs" / decision["doc"]).is_file()


@pytest.mark.parametrize("path", MARKDOWN, ids=lambda p: p.name)
def test_links_between_documents_resolve(path):
    for target in re.findall(r"\]\(([^)\s]+)\)", path.read_text("utf-8")):
        if target.startswith(("http://", "https://")):
            continue
        file, _, anchor = target.partition("#")
        linked = (path.parent / file) if file else path
        assert linked.is_file(), f"{path.name}: {target}"
        if anchor:
            assert anchor in _anchors(linked), f"{path.name}: {target}"


def test_site_document_links_exist():
    used = re.findall(
        r'DocLink file="([^"]+)"|FULL_DOC = \'([^\']+)\'',
        "".join(p.read_text("utf-8") for p in (ROOT / "web/src/components").rglob("*.jsx")),
    )
    files = {a or b for a, b in used}
    assert "METHODOLOGIE.md" in files
    for name in files:
        assert (ROOT / "docs" / name).is_file(), name
