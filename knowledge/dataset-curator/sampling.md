# Sampling the reviews

Goal: about 300 Video_Games reviews, balanced by star rating, readable, unique, with no
reviewer identifiers, and reproducible from a seed.

## Why stratify by star rating (project decision)

Amazon ratings are concentrated at 5 stars. A simple random sample would be mostly 5-star
reviews, leaving too few negative reviews to evaluate sentiment on. Stratified sampling takes
the same number from each star level: 60 per star x 5 = 300.

Consequence to state on the site: the sample is balanced on purpose, so it does NOT show the
real distribution of ratings in the category.

## Python facts used (standard library docs)

`random.seed(a=None, version=2)`: "Initialize the random number generator. If a is omitted or
None, the current system time is used." With an int, "its absolute value is used directly".

`random.sample(population, k, *, counts=None)`: "Return a k length list of unique elements
chosen from the population sequence. Used for random sampling without replacement."

- "If the sample size is larger than the population size, a ValueError is raised." Guard with
  `min(k, len(bucket))` and report any short bucket.
- Since 3.11 "The population must be a sequence"; sets are not accepted. Pass a list.
- "unique elements" means unique positions. If the list holds duplicates, both can be chosen,
  so deduplicate BEFORE sampling.

`random.Random([seed])`: the generator class. A private instance keeps the sampler independent
of any other code that touches the global generator.

Reproducibility: "By reusing a seed value, the same sequence should be reproducible from run
to run as long as multiple threads are not running." But "Most of the random module's
algorithms and seeding functions are subject to change across Python versions". So the same
seed on a different Python version may pick different reviews. **Commit the sampled JSON**;
treat the seed as documentation, not as the only way to get the sample back.

The module warning: "should not be used for security purposes". Irrelevant here; it is fine
for sampling.

`json`: `json.loads(line)` per line of the JSONL file. `json.dump(obj, fp, ensure_ascii=True,
indent=None, sort_keys=False, ...)`: with `ensure_ascii=False` "all characters will be
outputted as-is" (keeps accents and emoji readable; open the file with `encoding="utf-8"`).
"JSON is not a framed protocol", so write one list with one `dump` call, not repeated dumps
into the same file.

## Filters (project decisions; record the values used)

| Filter | Rule | Why |
| --- | --- | --- |
| Text present | `text` is a non-empty string | Rating-only rows are useless for NLP |
| Length, lower bound | at least 20 words | One-word reviews ("Great") give nothing to parse |
| Length, upper bound | at most 250 words | Keeps pages readable and VADER closer to its design range |
| Deduplication | drop repeated normalized text | Same review posted on several product variants |
| Language | optional: mostly ASCII letters | English models only |
| Verified purchase | optional: `verified_purchase` is True | Fewer spam reviews; state it if used |

## Reference implementation

One pass over the file, a reservoir per star level so memory stays small, then a seeded sort.

```python
import gzip, json, random, re

SEED = 42
PER_STAR = 60
MIN_WORDS, MAX_WORDS = 20, 250
KEEP = ("rating", "title", "text", "parent_asin", "verified_purchase", "helpful_vote")

def norm(text):
    return re.sub(r"\s+", " ", text).strip().lower()

rng = random.Random(SEED)
buckets = {s: [] for s in (1, 2, 3, 4, 5)}
seen_n = {s: 0 for s in buckets}
seen_text = set()

with gzip.open("Video_Games.jsonl.gz", "rt", encoding="utf-8") as fp:
    for line in fp:
        r = json.loads(line)
        text = (r.get("text") or "").strip()
        n_words = len(text.split())
        if not (MIN_WORDS <= n_words <= MAX_WORDS):
            continue
        key = hash(norm(text))
        if key in seen_text:
            continue
        seen_text.add(key)
        star = int(r["rating"])
        if star not in buckets:
            continue
        row = {k: r.get(k) for k in KEEP}          # user_id, images, asin never copied
        seen_n[star] += 1
        if len(buckets[star]) < PER_STAR:          # reservoir sampling (Algorithm R)
            buckets[star].append(row)
        else:
            j = rng.randrange(seen_n[star])
            if j < PER_STAR:
                buckets[star][j] = row

sample = [row for star in sorted(buckets) for row in buckets[star]]
rng.shuffle(sample)
for i, row in enumerate(sample, 1):
    row["id"] = f"r{i:03d}"                        # our own id, not derived from the user
    row["rating"] = int(row["rating"])

with open("data/reviews_sample.json", "w", encoding="utf-8") as f:
    json.dump(sample, f, ensure_ascii=False, indent=2)
```

Notes on the code:

- `hash()` of a str is salted per process (unverified here; standard Python behaviour), which
  is fine because the set is only used inside one run. Do not store those hashes.
- The whole-file pass is long (4.6M lines). For a quicker run, stop after the first N million
  lines and say so; then it is a sample of the first part of the file, not of the category.
- A simpler alternative when memory allows: collect all filtered rows per star in lists, then
  `rng.sample(rows, min(PER_STAR, len(rows)))`.
- `timestamp` is left out. If a year is wanted, derive it and keep only the year (the example
  record's timestamp is in milliseconds; see amazon-reviews-2023.md).

## Sample card to publish with the data

Write a small `sample_meta.json` next to the sample:

```json
{"source": "Amazon Reviews 2023, Video_Games (McAuley Lab)",
 "n": 300, "per_star": 60, "seed": 42, "python": "3.x.y",
 "min_words": 20, "max_words": 250, "dedup": "normalized review text",
 "fields_kept": ["id", "rating", "title", "text", "parent_asin", "verified_purchase", "helpful_vote"],
 "fields_dropped": ["user_id", "images", "asin", "timestamp"]}
```

Checks before handing the sample to the NLP agents: 5 buckets of the expected size, no
`user_id` key anywhere, no duplicate texts, min and max word counts inside the bounds.

## Sources

- https://docs.python.org/3/library/random.html
- https://docs.python.org/3/library/json.html
- https://amazon-reviews-2023.github.io/ (field names, file format)
- https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023 (example record)
