# Privacy: which fields are kept and which are dropped

Scope: the review records of Amazon Reviews 2023 (Video_Games) as described in the dataset's
field table. This file is a factual field-by-field record of what PixelPulse publishes. It is
not legal advice.

## Field decisions

| Field | Dataset explanation | Personal data? | Action |
| --- | --- | --- | --- |
| `user_id` | "ID of the reviewer" | Yes. A persistent pseudonymous identifier: the same value appears on every review by that person, so reviews can be linked to each other. | **Dropped.** Never written to any output file. |
| `images` | "Images that users post after they have received the product" (URLs) | Can be. User-uploaded photos may show people, homes or other identifying details. | **Dropped.** |
| `timestamp` | "Time of the review (unix time)" | Indirectly. An exact time plus the text makes a review easier to match to its public original. | **Dropped**, or reduced to the year if a date is needed. |
| `text` | "Text body of the user review." | Usually not, but it is free text written by a person and can contain names, ages, family details or locations. | Kept. It is the object of study. See the checks below. |
| `title` | "Title of the user review." | Same as `text`, shorter. | Kept. |
| `rating` | "Rating of the product (from 1.0 to 5.0)." | No. | Kept. |
| `verified_purchase` | "User purchase verification" | No (a flag about the review). | Kept. |
| `helpful_vote` | "Helpful votes of the review" | No (a count). | Kept. |
| `asin` | "ID of the product." | No. Product identifier. | Dropped (not needed). |
| `parent_asin` | "Parent ID of the product." | No. Product identifier. | Kept, to join to the product title in the metadata file. |

The example record on the dataset card shows what a `user_id` looks like
(`'AGKHLEW2SOWHNMFQIJGBECAF7INQ'`): an opaque string, not a name. It is still an identifier
for one person across the dataset, which is why it is removed.

## What replaces the identifier

Each sampled review gets a project id such as `r001` to `r300`, assigned after shuffling.
It is not derived from `user_id`, `asin` or the timestamp, so it cannot be mapped back.

## Checks on the published sample

1. No output file under the site folder contains the key `user_id` or the key `images`:

```python
import json
rows = json.load(open("data/reviews_sample.json", encoding="utf-8"))
banned = {"user_id", "images", "timestamp", "asin"}
assert not any(banned & row.keys() for row in rows)
```

2. Scan the kept text for obvious direct identifiers and remove or replace a review that has
   them (a different review from the same star bucket takes its place):

```python
import re
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"\b(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4}\b")
flagged = [r["id"] for r in rows if EMAIL.search(r["text"]) or PHONE.search(r["text"])]
```

3. Read the 300 reviews once by eye for full names of private people. Names of game
   characters, studios and public figures are expected and stay.

## Limits to state honestly

- Review text is public on Amazon. Someone could search for a quoted sentence and find the
  original review and its author's public profile. Dropping `user_id` removes the direct link
  in our files; it does not make quoted text anonymous.
- spaCy's NER tags `PERSON` entities in the text. These are mostly game characters, but the
  entity charts could surface a private person's name if one is in a review. Check the PERSON
  list before publishing it.
- Only the processed sample is published. The raw category file is not redistributed
  (see amazon-reviews-2023.md for what the dataset pages state about licence: nothing).

## Wording for the site's data page

"PixelPulse uses a sample of about 300 reviews from the Video_Games category of Amazon Reviews
2023 (McAuley Lab). Reviewer IDs, review images and timestamps were removed before analysis;
each review carries only a project-assigned id. Review text is shown as written by its author."

## Sources

- https://amazon-reviews-2023.github.io/ (review field table)
- https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023 (field table, example record)
