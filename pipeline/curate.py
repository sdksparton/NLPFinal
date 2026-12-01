"""Curate a small, balanced review sample from the raw Amazon Reviews 2023 file.

Owner: dataset-curator agent.

This runs ONCE on a developer machine, not on Netlify. The output
(data/reviews.json) is committed, so the Netlify build never downloads
the multi-gigabyte source file.

Usage:
    python pipeline/curate.py data/raw/vg_head.jsonl
"""
from __future__ import annotations

import html
import json
import random
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "reviews.json"

SEED = 1337
PER_RATING = 60          # 5 star levels x 60 = 300 reviews
MIN_CHARS, MAX_CHARS = 90, 650

# Reviews with these words are skipped so the demo stays classroom safe.
BLOCKLIST = re.compile(
    r"\b(fuck\w*|shit\w*|bitch\w*|porn\w*|sex\w*|nude\w*|rape\w*|slut\w*|"
    r"asshole\w*|dick|cock|pussy|nazi\w*|retard\w*)\b",
    re.I,
)
HTML = re.compile(r"<[^>]+>|\[\[VIDEOID:[^\]]*\]\]")
ENGLISH_HINTS = {"the", "and", "is", "it", "this", "was", "for", "with", "not", "but"}
SPACES = re.compile(r"\s+")


def clean(text: str) -> str:
    text = HTML.sub(" ", html.unescape(text or ""))
    text = text.replace("’", "'").replace("‘", "'")
    text = text.replace("“", '"').replace("”", '"')
    return SPACES.sub(" ", text).strip()


def looks_english(text: str) -> bool:
    if not text:
        return False
    ascii_share = sum(ch.isascii() for ch in text) / len(text)
    letters = sum(ch.isalpha() for ch in text) / len(text)
    hints = len(ENGLISH_HINTS & set(text.lower().split()))
    return ascii_share > 0.98 and letters > 0.7 and hints >= 3


def main(raw_path: str) -> None:
    buckets: dict[int, list[dict]] = {r: [] for r in range(1, 6)}
    seen: set[str] = set()

    with open(raw_path, encoding="utf-8") as fh:
        for line in fh:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue  # the last line of a partial download can be cut off
            text = clean(row.get("text", ""))
            title = clean(row.get("title", ""))
            rating = int(row.get("rating", 0))
            if rating not in buckets:
                continue
            if not (MIN_CHARS <= len(text) <= MAX_CHARS):
                continue
            if not looks_english(text) or BLOCKLIST.search(text + " " + title):
                continue
            key = text.lower()[:80]
            if key in seen:
                continue
            seen.add(key)
            year = datetime.fromtimestamp(
                row.get("timestamp", 0) / 1000, tz=timezone.utc
            ).year
            # user_id, asin and images are deliberately NOT copied.
            buckets[rating].append(
                {
                    "rating": rating,
                    "title": title,
                    "text": text,
                    "year": year,
                    "verified": bool(row.get("verified_purchase")),
                }
            )

    rng = random.Random(SEED)
    sample: list[dict] = []
    for rating in sorted(buckets):
        pool = buckets[rating]
        rng.shuffle(pool)
        sample.extend(pool[:PER_RATING])
    rng.shuffle(sample)
    for i, row in enumerate(sample, start=1):
        row["id"] = i

    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "source": "Amazon Reviews 2023, Video_Games category (McAuley Lab, UCSD)",
        "source_url": "https://amazon-reviews-2023.github.io/",
        "citation": "Hou et al., 2024. Bridging Language and Items for Retrieval "
        "and Recommendation. arXiv:2403.03952",
        "seed": SEED,
        "count": len(sample),
        "reviews": sample,
    }
    OUT.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    sizes = {r: len(v) for r, v in buckets.items()}
    print(f"pool per rating: {sizes}")
    print(f"wrote {len(sample)} reviews to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python pipeline/curate.py <raw .jsonl file>")
    main(sys.argv[1])
