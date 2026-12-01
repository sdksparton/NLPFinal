"""Tests for PixelPulse. Owner: qa-engineer agent.

Run from the repo root after a build:
    python pipeline/build.py
    python -m pytest -q
"""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from nlp import nltk_core, spacy_core  # noqa: E402

nltk_core.add_data_path(str(ROOT / ".nltk_data"))
SITE = ROOT / "site"


@pytest.fixture(scope="session")
def nlp():
    return spacy_core.build_nlp()


@pytest.fixture(scope="session")
def summary():
    return json.loads((SITE / "data" / "summary.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def reviews():
    return json.loads((SITE / "data" / "reviews.json").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ NLTK
@pytest.mark.parametrize(
    "text,label",
    [
        ("This game is amazing, I love it!", "positive"),
        ("Terrible controller. It broke and I hate it.", "negative"),
        ("It comes in a box.", "neutral"),
    ],
)
def test_vader_labels(text, label):
    assert nltk_core.sentiment(text)["label"] == label


def test_vader_thresholds():
    assert nltk_core.label_for(0.05) == "positive"
    assert nltk_core.label_for(-0.05) == "negative"
    assert nltk_core.label_for(0.049) == "neutral"


def test_negation_flips_phrase_score():
    assert nltk_core.phrase_score("good") > 0
    assert nltk_core.phrase_score("not good") < 0


def test_stopwords_removed():
    kept = nltk_core.content_words("The battery is the best thing about this controller")
    assert "the" not in kept and "is" not in kept
    assert "battery" in kept and "controller" in kept


def test_tokenizer_splits_punctuation():
    assert nltk_core.tokenize("Great game, right?") == ["Great", "game", ",", "right", "?"]


def test_key_phrases_never_cross_reviews():
    phrases = nltk_core.key_phrases(["boss fight"] * 3 + ["fight club"] * 3, min_freq=3)
    assert {p["phrase"] for p in phrases} == {"boss fight", "fight club"}


def test_analyze_one_is_json_ready():
    out = nltk_core.analyze_one("The graphics are great. The controls are awful!")
    json.dumps(out)
    assert out["sentence_count"] == 2
    assert out["overall"]["label"] in {"positive", "neutral", "negative"}
    assert any(t["v"] and t["v"] > 0 for t in out["tokens"])
    assert any(t["v"] and t["v"] < 0 for t in out["tokens"])


# ----------------------------------------------------------------- spaCy
def test_ruler_runs_before_ner(nlp):
    names = nlp.pipe_names
    assert names.index("entity_ruler") < names.index("ner")


@pytest.mark.parametrize(
    "text,label,name",
    [
        ("I play it on my PS5 every night.", "PLATFORM", "PlayStation 5"),
        ("Got it for the nintendo switch.", "PLATFORM", "Nintendo Switch"),
        ("Zelda is the best series ever.", "GAME", "The Legend of Zelda"),
        ("My Logitech mouse died.", "BRAND", "Logitech"),
        ("We love Mario Kart.", "GAME", "Mario"),
    ],
)
def test_entity_ruler(nlp, text, label, name):
    found = {(e["label"], e["name"]) for e in spacy_core.entities(nlp(text))}
    assert (label, name) in found


def test_lowercase_switch_verb_is_not_a_console(nlp):
    ents = spacy_core.entities(nlp("You can switch weapons at any time."))
    assert not [e for e in ents if e["label"] == "PLATFORM"]


def test_jargon_is_dropped(nlp):
    for doc in nlp.pipe(["The USB cable is short.", "RGB lighting looks cool.", "The DLC is fun."]):
        for e in spacy_core.entities(doc):
            if e["text"].lower() in spacy_core.JARGON:
                assert e["dropped"]


def test_aspect_pair_predicative(nlp):
    pairs = spacy_core.aspect_pairs(nlp("The battery life is terrible."))
    assert {"aspect": "battery life", "opinion": "terrible"}.items() <= pairs[0].items()


def test_aspect_pair_attributive(nlp):
    pairs = spacy_core.aspect_pairs(nlp("It has great graphics."))
    assert any(p["aspect"].startswith("graphic") and p["opinion"] == "great" for p in pairs)


def test_aspect_pair_negation(nlp):
    pairs = spacy_core.aspect_pairs(nlp("The sound is not good."))
    assert any(p["aspect"] == "sound" and p["opinion"] == "not good" for p in pairs)


def test_combined_score_uses_both_libraries(nlp):
    pair = spacy_core.aspect_pairs(nlp("The sound is not good."))[0]   # spaCy
    assert nltk_core.phrase_score(pair["opinion"]) < 0                  # NLTK


# ------------------------------------------------------------ build output
def test_summary_shape(summary):
    assert summary["meta"]["review_count"] == 300
    assert sum(summary["nltk"]["labels"].values()) == 300
    assert len(summary["nltk"]["top_words"]["all"]) >= 15
    assert len(summary["nltk"]["key_phrases"]) >= 10
    labels = {t["label"] for t in summary["spacy"]["entities"]}
    assert {"PLATFORM", "BRAND", "GAME", "PERSON", "ORG"} <= labels
    assert len(summary["aspects"]["rows"]) >= 10
    assert "<svg" in summary["displacy"]["parse"]["svg"]


def test_confusion_matrix_adds_up(summary):
    ev = summary["evaluation"]
    assert sum(sum(row.values()) for row in ev["matrix"].values()) == ev["total"]
    assert 0 < ev["three_class_accuracy"] < 1
    assert ev["ner"]["ruler"]["precision"] > ev["ner"]["model"]["precision"]


def test_entity_offsets_match_text(reviews):
    for r in reviews:
        for start, end, label, name, src in r["ents"]:
            assert r["text"][start:end].strip(), (r["id"], start, end)
            assert src in {"model", "ruler"}


def test_no_personal_ids_published(reviews):
    for r in reviews:
        assert set(r) == {"id", "rating", "title", "text", "year", "verified",
                          "compound", "label", "ents", "pairs"}
        assert not re.search(r"\bA[A-Z0-9]{20,}\b", r["text"])  # Amazon user-id shape


def test_browser_bundle():
    with zipfile.ZipFile(SITE / "py" / "nltk_data.zip") as zf:
        names = set(zf.namelist())
    assert "sentiment/vader_lexicon.zip" in names
    assert "corpora/stopwords/english" in names
    assert any(n.startswith("tokenizers/punkt_tab/english/") for n in names)
    assert (SITE / "py" / "nltk_core.py").read_text(encoding="utf-8") == \
        (ROOT / "nlp" / "nltk_core.py").read_text(encoding="utf-8")


def test_pages_exist_and_link_resources():
    index = (SITE / "index.html").read_text(encoding="utf-8")
    resources = (SITE / "resources.html").read_text(encoding="utf-8")
    assert 'href="resources.html"' in index
    for needle in ("nltk.org", "spacy.io", "pyodide.org", "docs.netlify.com", "github.com/sdksparton/NLPFinal"):
        assert needle in resources
    assert index.count('class="tag nltk"') >= 3 and index.count('class="tag spacy"') >= 2


# ------------------------------------------------------------- agent team
def test_team_json_matches_repo():
    team = json.loads((SITE / "data" / "team.json").read_text(encoding="utf-8"))
    ids = {a["id"] for a in team["agents"]}
    files = {p.stem for p in (ROOT / ".claude" / "agents").glob("*.md")}
    assert ids == files and {"nltk-expert", "spacy-expert", "orchestrator", "meta-agent"} <= ids
    skill_names = {s["name"] for s in team["skills"]}
    assert skill_names == {p.parent.name for p in (ROOT / ".claude" / "skills").glob("*/SKILL.md")}
    for a in team["agents"]:
        assert a["persona"] and a["personality"] and a["job"] and a["owns"], a["id"]
        assert a["model"] in {"opus", "sonnet", "haiku"}
        assert set(a["skills"]) <= skill_names
        assert a["knowledge"] and a["knowledge_with_sources"] == len(a["knowledge"]), a["id"]
    assert all(s["agents"] for s in team["skills"])


def test_team_page_is_linked_and_names_owners():
    index = (SITE / "index.html").read_text(encoding="utf-8")
    assert (SITE / "team.html").exists() and 'href="team.html"' in index
    assert index.count('class="owner"') == 7
    for agent in ("nltk-expert", "spacy-expert", "pyodide-engineer", "nlp-evaluator"):
        assert f"team.html#agent-{agent}" in index


def test_team_review_is_published_as_reported():
    team = json.loads((SITE / "data" / "team.json").read_text(encoding="utf-8"))
    source = json.loads((ROOT / "reports" / "team-review.json").read_text(encoding="utf-8"))
    assert team["review"] == source
    ids = {a["id"] for a in team["agents"]}
    assert source["coordinator"] in ids and {r["agent"] for r in source["reviews"]} <= ids
