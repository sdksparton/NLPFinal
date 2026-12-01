"""Markup-injection checks. Owner: qa-engineer agent.

Review text and visitor text must never become markup. These tests cover the
two places where HTML is allowed (build-time displaCy output) and make sure
the rest of the browser code stays on textContent / createTextNode.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from nlp import spacy_core  # noqa: E402

SITE = ROOT / "site"
HOSTILE = '<script>alert(1)</script> <img src=x onerror=alert(2)> "quote" & Zelda on the Nintendo Switch'
SAFE_TAGS = {"div", "mark", "span", "svg", "g", "path", "text", "textPath", "tspan"}


@pytest.fixture(scope="module")
def nlp():
    return spacy_core.build_nlp()


def _tags(html: str) -> set[str]:
    return set(re.findall(r"<([A-Za-z][A-Za-z0-9]*)", html))


def test_displacy_entities_escape_hostile_text(nlp):
    html = spacy_core.render_entities(nlp(HOSTILE))
    assert "<script" not in html.lower()
    assert "<img" not in html.lower()
    assert _tags(html) <= SAFE_TAGS


def test_displacy_parse_escapes_hostile_text(nlp):
    svg = spacy_core.render_parse(nlp(HOSTILE))
    assert "<script" not in svg.lower()
    assert "<img" not in svg.lower()
    assert _tags(svg) <= SAFE_TAGS


def test_published_displacy_has_only_safe_tags():
    summary = json.loads((SITE / "data" / "summary.json").read_text(encoding="utf-8"))
    blobs = [e["html"] for e in summary["displacy"]["entities"]] + [summary["displacy"]["parse"]["svg"]]
    for blob in blobs:
        assert _tags(blob) <= SAFE_TAGS
        assert not re.search(r"\bon\w+\s*=|javascript:", blob, re.I)


def test_innerhtml_only_used_for_displacy():
    """innerHTML may appear only for the two displaCy values in app.js."""
    pattern = re.compile(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write")
    for js in sorted((SITE / "assets").glob("*.js")):
        source = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), js.read_text(encoding="utf-8"), flags=re.S)
        lines = [(n, line.strip()) for n, line in enumerate(source.splitlines(), 1)
                 if pattern.search(line) and not line.strip().startswith("//")]
        if js.name != "app.js":
            assert lines == [], f"{js.name} uses HTML insertion: {lines}"
        else:
            for n, line in lines:
                assert "d.html" in line or "p.svg" in line, f"app.js:{n} unexpected HTML insertion: {line}"
