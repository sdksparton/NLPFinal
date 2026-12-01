"""Build PixelPulse: run NLTK and spaCy over the reviews, write static JSON.

Owner: build-pipeline-engineer agent.

This is the single entry point Netlify runs (see netlify.toml):

    python pipeline/build.py

Steps
  1. Download the three NLTK data packages into .nltk_data/.
  2. NLTK: VADER sentiment, word frequency, collocations   (nlp/nltk_core.py)
  3. spaCy: entities, EntityRuler, noun chunks, lemmas,
            dependency-based aspect pairs, displaCy          (nlp/spacy_core.py)
  4. Combine: spaCy finds aspect + opinion, VADER scores the opinion.
  5. Evaluate honestly against the star ratings.
  6. Write site/data/*.json and the files Pyodide needs in site/py/.

Any failure exits non-zero so Netlify marks the deploy as failed instead of
publishing a broken site.
"""
from __future__ import annotations

import json
import shutil
import sys
import time
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import nltk  # noqa: E402
import spacy  # noqa: E402

from nlp import nltk_core, spacy_core  # noqa: E402

DATA_IN = ROOT / "data" / "reviews.json"
SITE = ROOT / "site"
DATA_OUT = SITE / "data"
PY_OUT = SITE / "py"
NLTK_DIR = ROOT / ".nltk_data"
REPORTS = ROOT / "reports"
GOLD = ROOT / "data" / "ner_gold.json"

# Only these NLTK data files are shipped to the browser (about 0.5 MB zipped).
BROWSER_NLTK_FILES = (
    "tokenizers/punkt_tab/english/",
    "corpora/stopwords/english",
    "sentiment/vader_lexicon.zip",
)


def log(msg: str) -> None:
    print(f"[build] {msg}", flush=True)


def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    log(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size / 1024:.0f} KB)")


# ---------------------------------------------------------------------------
def step_nltk_data() -> None:
    NLTK_DIR.mkdir(exist_ok=True)
    for package in nltk_core.NLTK_PACKAGES:
        if not nltk.download(package, download_dir=str(NLTK_DIR), quiet=True):
            sys.exit(f"[build] could not download NLTK data package: {package}")
    nltk_core.add_data_path(str(NLTK_DIR))
    log(f"NLTK data ready: {', '.join(nltk_core.NLTK_PACKAGES)}")


def step_browser_bundle() -> None:
    """Copy the NLTK code and a small data zip for the Pyodide live box."""
    PY_OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "nlp" / "nltk_core.py", PY_OUT / "nltk_core.py")
    bundle = PY_OUT / "nltk_data.zip"
    count = 0
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(NLTK_DIR.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(NLTK_DIR).as_posix()
            if any(rel == p or (p.endswith("/") and rel.startswith(p)) for p in BROWSER_NLTK_FILES):
                zf.write(path, rel)
                count += 1
    if count < 3:
        sys.exit("[build] NLTK browser bundle is missing files")
    log(f"browser bundle: {count} files, {bundle.stat().st_size / 1024:.0f} KB")


# ---------------------------------------------------------------------------
def expected_label(star: int) -> str:
    return "negative" if star <= 2 else "neutral" if star == 3 else "positive"


def evaluate(reviews: list[dict]) -> dict:
    """Compare VADER's label with the star rating (a weak, noisy label)."""
    classes = ("positive", "neutral", "negative")
    matrix = {exp: {pred: 0 for pred in classes} for exp in classes}
    for r in reviews:
        matrix[expected_label(r["rating"])][r["vader"]["label"]] += 1
    total = len(reviews)
    correct = sum(matrix[c][c] for c in classes)

    per_class = {}
    for c in classes:
        tp = matrix[c][c]
        predicted = sum(matrix[e][c] for e in classes)
        actual = sum(matrix[c].values())
        precision = tp / predicted if predicted else 0.0
        recall = tp / actual if actual else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[c] = {
            "precision": round(precision, 3), "recall": round(recall, 3),
            "f1": round(f1, 3), "support": actual,
        }

    polar = [r for r in reviews if r["rating"] != 3]
    polar_ok = sum(1 for r in polar if r["vader"]["label"] == expected_label(r["rating"]))

    def miss(r):
        return {"id": r["id"], "rating": r["rating"], "compound": r["vader"]["compound"],
                "title": r["title"], "text": r["text"]}

    low_star_high = sorted(
        (r for r in reviews if r["rating"] <= 2 and r["vader"]["label"] == "positive"),
        key=lambda r: -r["vader"]["compound"])[:4]
    high_star_low = sorted(
        (r for r in reviews if r["rating"] >= 4 and r["vader"]["label"] == "negative"),
        key=lambda r: r["vader"]["compound"])[:4]
    return {
        "three_class_accuracy": round(correct / total, 3),
        "three_class_correct": correct,
        "total": total,
        "polar_accuracy": round(polar_ok / len(polar), 3),
        "polar_correct": polar_ok,
        "polar_total": len(polar),
        "matrix": matrix,
        "per_class": per_class,
        "macro_f1": round(sum(v["f1"] for v in per_class.values()) / 3, 3),
        "misses": {
            "low_star_scored_positive": [miss(r) for r in low_star_high],
            "high_star_scored_negative": [miss(r) for r in high_star_low],
        },
    }


def evaluate_ner(reviews: list[dict]) -> dict | None:
    """Precision of the entities on a hand-labelled sample (data/ner_gold.json)."""
    if not GOLD.exists():
        return None
    gold = json.loads(GOLD.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in reviews}

    def find(g):
        return next((e for e in by_id[g["id"]]["all_ents"] if e["text"] == g["text"]), None)

    def tally(use_dropped: bool) -> dict:
        stats = {"model": [0, 0], "ruler": [0, 0]}
        for g in gold["entries"]:
            ent = find(g)
            if ent is None or (ent["dropped"] and not use_dropped):
                continue  # not predicted (any more), so it cannot be a wrong prediction
            stats[ent["src"]][0] += int(ent["label"] == g["truth"])
            stats[ent["src"]][1] += 1
        return {
            src: {"right": ok, "checked": n, "precision": round(ok / n, 3) if n else 0.0}
            for src, (ok, n) in stats.items()
        }

    before, after = tally(True), tally(False)
    examples = []
    for g in gold["entries"]:
        ent = find(g)
        if g["note"] and ent is not None:
            examples.append(
                {"text": g["text"], "label": ent["label"], "correct": ent["label"] == g["truth"],
                 "note": g["note"], "removed": ent["dropped"]}
            )
    return {
        "method": gold["method"],
        "gold_size": len(gold["entries"]),
        "before": before,
        "model": after["model"],
        "ruler": after["ruler"],
        "examples": examples[:10],
    }


def combine_aspects(reviews: list[dict]) -> list[dict]:
    """spaCy found (aspect, opinion); NLTK's VADER scores the opinion phrase."""
    agg: dict[str, dict] = defaultdict(
        lambda: {"scores": [], "opinions": Counter(), "examples": [], "reviews": set()}
    )
    for r in reviews:
        for pair in r["pairs"]:
            if pair["score"] == 0:
                continue  # 'new controller': an adjective, but not an opinion
            a = agg[pair["aspect"]]
            a["scores"].append(pair["score"])
            a["opinions"][pair["opinion"]] += 1
            a["reviews"].add(r["id"])
            if len(a["examples"]) < 3 and len(pair["sentence"]) < 170:
                a["examples"].append(
                    {"sentence": pair["sentence"], "opinion": pair["opinion"],
                     "score": pair["score"], "id": r["id"]}
                )
    rows = []
    for aspect, a in agg.items():
        n = len(a["scores"])
        if n < 3:
            continue
        rows.append(
            {
                "aspect": aspect,
                "mentions": n,
                "reviews": len(a["reviews"]),
                "mean": round(sum(a["scores"]) / n, 3),
                "positive": sum(1 for s in a["scores"] if s > 0),
                "negative": sum(1 for s in a["scores"] if s < 0),
                "opinions": [{"text": o, "count": c} for o, c in a["opinions"].most_common(6)],
                "examples": a["examples"],
            }
        )
    rows.sort(key=lambda row: -row["mentions"])
    return rows[:28]


def pick_displacy_samples(nlp, reviews: list[dict], docs) -> dict:
    scored = []
    for r, doc in zip(reviews, docs):
        labels = {e["label"] for e in r["ents"]}
        if len(r["text"]) <= 380 and len(labels) >= 2:
            scored.append((len(labels), len(r["ents"]), r, doc))
    scored.sort(key=lambda x: (-x[0], -x[1]))
    ents_html = [
        {"id": r["id"], "rating": r["rating"], "html": spacy_core.render_entities(doc)}
        for _, _, r, doc in scored[:5]
    ]

    parse_sentence = "The battery life is terrible."
    for r in reviews:
        hit = next(
            (p for p in r["pairs"]
             if p["pattern"] == "nsubj+acomp" and p["score"] != 0
             and 4 <= len(p["sentence"].split()) <= 7 and " " in p["aspect"]),
            None,
        )
        if hit:
            parse_sentence = hit["sentence"]
            break
    parse_doc = nlp(parse_sentence)
    return {
        "entities": ents_html,
        "parse": {
            "sentence": parse_sentence,
            "svg": spacy_core.render_parse(parse_doc),
            "pairs": [
                {"aspect": p["aspect"], "opinion": p["opinion"],
                 "score": nltk_core.phrase_score(p["opinion"])}
                for p in spacy_core.aspect_pairs(parse_doc)
            ],
            "tokens": [
                {"text": t.text, "pos": t.pos_, "dep": t.dep_, "head": t.head.text, "lemma": t.lemma_}
                for t in parse_doc
            ],
        },
    }


def write_report(summary: dict) -> None:
    ev, sp, nl = summary["evaluation"], summary["spacy"], summary["nltk"]
    lines = [
        "# Build report",
        "",
        f"Generated by `pipeline/build.py` on {summary['meta']['built_at']}.",
        "",
        f"- Reviews analysed: **{summary['meta']['review_count']}**",
        f"- NLTK {summary['meta']['nltk_version']}: {nl['token_total']} tokens, "
        f"{nl['vocabulary']} distinct words, {nl['sentence_total']} sentences",
        f"- spaCy {summary['meta']['spacy_version']} ({summary['meta']['spacy_model']} "
        f"{summary['meta']['spacy_model_version']}): {sp['entity_total']} entities "
        f"({sp['entity_from_model']} from the model, {sp['entity_from_ruler']} from the EntityRuler), "
        f"{sp['pair_total']} aspect/opinion pairs",
        "",
        "## VADER against star ratings",
        "",
        "Stars are a weak label: 1-2 = negative, 3 = neutral, 4-5 = positive.",
        "",
        f"- Three-class accuracy: **{ev['three_class_accuracy']:.1%}** "
        f"({ev['three_class_correct']}/{ev['total']})",
        f"- Accuracy on 1-2 and 4-5 star reviews only: **{ev['polar_accuracy']:.1%}** "
        f"({ev['polar_correct']}/{ev['polar_total']})",
        f"- Macro F1: **{ev['macro_f1']}**",
        "",
        "| stars say \\ VADER says | positive | neutral | negative |",
        "|---|---|---|---|",
    ]
    for exp in ("positive", "neutral", "negative"):
        row = ev["matrix"][exp]
        lines.append(f"| {exp} | {row['positive']} | {row['neutral']} | {row['negative']} |")
    lines += ["", "| class | precision | recall | F1 | reviews |", "|---|---|---|---|---|"]
    for c, m in ev["per_class"].items():
        lines.append(f"| {c} | {m['precision']} | {m['recall']} | {m['f1']} | {m['support']} |")
    ner = ev.get("ner")
    if ner:
        lines += [
            "", "## spaCy entities against a hand-checked sample", "",
            f"{ner['gold_size']} entities were checked by hand. {ner['method']}", "",
            "| source | before fix round | after fix round |", "|---|---|---|",
        ]
        for src, name in (("model", "en_core_web_sm"), ("ruler", "EntityRuler")):
            b, a = ner["before"][src], ner[src]
            lines.append(
                f"| {name} | {b['right']}/{b['checked']} = {b['precision']:.0%} "
                f"| {a['right']}/{a['checked']} = {a['precision']:.0%} |"
            )
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "build-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    log("wrote reports/build-report.md")


# ---------------------------------------------------------------------------
def read_frontmatter(path: Path) -> tuple[dict, str]:
    """Tiny reader for the frontmatter in our agent and skill files.

    Handles `key: value`, JSON-quoted values and `key:` followed by `  - item`
    lines. That is all those files use, so no YAML package is needed.
    """
    text = path.read_text(encoding="utf-8")
    _, front, body = text.split("---\n", 2)
    meta: dict = {}
    key = None
    for line in front.splitlines():
        if line.startswith("  - ") and key:
            meta[key].append(line[4:].strip())
        elif ":" in line:
            key, value = line.split(":", 1)
            key, value = key.strip(), value.strip()
            if not value:
                meta[key] = []
            elif value.startswith('"'):
                meta[key] = json.loads(value)
            else:
                meta[key] = value
    return meta, body


def step_team() -> None:
    """Write site/data/team.json from the real agent, skill and knowledge files,
    so the Agents page always matches the repository."""
    import re

    skills = {}
    for path in sorted((ROOT / ".claude" / "skills").glob("*/SKILL.md")):
        meta, _ = read_frontmatter(path)
        skills[meta["name"]] = {"name": meta["name"], "description": meta["description"], "agents": []}

    def field(body: str, label: str) -> str:
        hit = re.search(rf"\*\*{re.escape(label)}:\*\*\s*(.+)", body)
        return hit.group(1).strip() if hit else ""

    agents = []
    for path in sorted((ROOT / ".claude" / "agents").glob("*.md")):
        meta, body = read_frontmatter(path)
        name = meta["name"]
        heading = re.search(r"^# (.+?), the (.+)$", body, re.M)
        notes = sorted(p for p in (ROOT / "knowledge" / name).glob("*.md") if p.name != "README.md")
        sourced = sum("## Sources" in p.read_text(encoding="utf-8") for p in notes)
        for skill in meta.get("skills", []):
            skills[skill]["agents"].append(name)
        agents.append(
            {
                "id": name,
                "persona": heading.group(1) if heading else name,
                "role": heading.group(2) if heading else name,
                "model": meta.get("model", "inherit"),
                "tools": meta.get("tools", "all tools"),
                "personality": field(body, "Personality"),
                "job": field(body, "Your job"),
                "owns": field(body, "You own"),
                "skills": meta.get("skills", []),
                "knowledge": [p.stem for p in notes],
                "knowledge_with_sources": sourced,
            }
        )
    if len(agents) < 2 or not any(a["id"] == "nltk-expert" for a in agents):
        sys.exit("[build] agent files are missing")
    review_path = REPORTS / "team-review.json"
    review = json.loads(review_path.read_text(encoding="utf-8")) if review_path.exists() else None
    write_json(
        DATA_OUT / "team.json",
        {
            "review": review,
            "agents": agents,
            "skills": sorted(skills.values(), key=lambda s: (-len(s["agents"]), s["name"])),
            "totals": {
                "agents": len(agents),
                "skills": len(skills),
                "notes": sum(len(a["knowledge"]) for a in agents),
                "notes_with_sources": sum(a["knowledge_with_sources"] for a in agents),
            },
        },
    )


def main() -> None:
    started = time.time()
    source = json.loads(DATA_IN.read_text(encoding="utf-8"))
    reviews = source["reviews"]
    if not reviews:
        sys.exit("[build] data/reviews.json has no reviews")
    log(f"loaded {len(reviews)} reviews")

    step_nltk_data()

    # --- NLTK -------------------------------------------------------------
    for r in reviews:
        r["vader"] = nltk_core.sentiment(r["text"])
    nltk_stats = nltk_core.corpus_stats(reviews)
    log(f"NLTK done: {nltk_stats['labels']}")

    # --- spaCy ------------------------------------------------------------
    nlp = spacy_core.build_nlp()
    docs = list(nlp.pipe((r["text"] for r in reviews), batch_size=64))
    results = [spacy_core.analyze_doc(doc) for doc in docs]
    for r, res in zip(reviews, results):
        r["all_ents"] = res["ents"]                       # before the fix round
        res["ents"] = [e for e in res["ents"] if not e["dropped"]]
        r["ents"] = res["ents"]
        r["pairs"] = res["pairs"]
    spacy_stats = spacy_core.corpus_stats(results)
    log(f"spaCy done: {spacy_stats['entity_total']} entities, {spacy_stats['pair_total']} pairs")

    # --- NLTK + spaCy -----------------------------------------------------
    for r in reviews:
        for pair in r["pairs"]:
            pair["score"] = nltk_core.phrase_score(pair["opinion"])
    aspects = combine_aspects(reviews)
    scored_pairs = sum(1 for r in reviews for p in r["pairs"] if p["score"] != 0)
    log(f"combined: {len(aspects)} aspects from {scored_pairs} opinionated pairs")

    evaluation = evaluate(reviews)
    evaluation["ner"] = evaluate_ner(reviews)
    samples = pick_displacy_samples(nlp, reviews, docs)

    summary = {
        "meta": {
            "built_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "review_count": len(reviews),
            "source": source["source"],
            "source_url": source["source_url"],
            "citation": source["citation"],
            "nltk_version": nltk.__version__,
            "spacy_version": spacy.__version__,
            "spacy_model": spacy_core.MODEL,
            "spacy_model_version": nlp.meta["version"],
            "pipeline": nlp.pipe_names,
            "python_version": sys.version.split()[0],
            "ruler_patterns": len(nlp.get_pipe("entity_ruler").patterns),
        },
        "nltk": nltk_stats,
        "spacy": spacy_stats,
        "aspects": {"rows": aspects, "scored_pairs": scored_pairs},
        "evaluation": evaluation,
        "displacy": samples,
    }
    write_json(DATA_OUT / "summary.json", summary)

    slim = [
        {
            "id": r["id"], "rating": r["rating"], "title": r["title"], "text": r["text"],
            "year": r["year"], "verified": r["verified"],
            "compound": r["vader"]["compound"], "label": r["vader"]["label"],
            "ents": [[e["start"], e["end"], e["label"], e["name"], e["src"]] for e in r["ents"]],
            "pairs": [[p["aspect"], p["opinion"], p["score"]] for p in r["pairs"] if p["score"] != 0],
        }
        for r in reviews
    ]
    write_json(DATA_OUT / "reviews.json", slim)

    step_browser_bundle()
    step_team()
    write_report(summary)
    log(f"done in {time.time() - started:.1f}s")


if __name__ == "__main__":
    main()
