# 03 - Dataset: Amazon Reviews 2023, Video_Games

## What it is

Amazon Reviews 2023 is a large review dataset "collected in 2023 by McAuley Lab" at UC San Diego.
The project site reports 571.54M reviews across 33 categories, covering May 1996 to September 2023.

PixelPulse uses only the **Video_Games** category. Numbers from the site's category table:

| Category | Users | Items | Ratings |
| --- | --- | --- | --- |
| Video_Games | 2.8M | 137.2K | 4.6M |

The app does not use all of this. It uses a sample of about 300 reviews.

Where to get it:

- Project site: https://amazon-reviews-2023.github.io/
- Direct review file: https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/review_categories/Video_Games.jsonl.gz
- Hugging Face: `McAuley-Lab/Amazon-Reviews-2023`

## Fields

Review fields as listed on the project site:

| Field | Type | Meaning | Used by PixelPulse |
| --- | --- | --- | --- |
| `rating` | float | 1.0 to 5.0 | yes |
| `title` | str | review title | yes |
| `text` | str | review body | yes |
| `timestamp` | int | time of the review (unix time) | yes |
| `verified_purchase` | bool | purchase verification | yes |
| `helpful_vote` | int | helpful votes | no |
| `images` | list | image URLs posted by the reviewer | no, dropped |
| `asin` | str | product ID | no, dropped |
| `parent_asin` | str | parent product ID | no, dropped |
| `user_id` | str | reviewer ID | no, dropped |

Two things to watch, both visible on the site itself:

- The field table says `timestamp`, but the sample record on the same page shows
  `sort_timestamp` with a 13-digit value (`1634275259292`). That is milliseconds, not seconds.
  The sampling script should read either key and divide by 1000 when the value is larger than
  about 10^11.

## How to load it

The Hugging Face card's example is:

```python
load_dataset("McAuley-Lab/Amazon-Reviews-2023", "raw_review_All_Beauty", trust_remote_code=True)
```

This relies on a loading script. `datasets` 4.0.0 and later no longer support dataset scripts
or `trust_remote_code` (see the Hugging Face forum thread in Sources). The card's front matter
only lists `raw_meta_*` configs, including `raw_meta_Video_Games`. So on a current install the
review example is likely to fail. This was not run during research.

Safer route: download `Video_Games.jsonl.gz` from the direct link once, on a laptop, and read it
as a stream. The file size was not checked; with 4.6M reviews it is large, so read line by line.

```python
import gzip, json
with gzip.open("Video_Games.jsonl.gz", "rt", encoding="utf-8") as fp:
    for line in fp:
        review = json.loads(line)
```

## Sampling plan

Goal: about 300 reviews that are balanced, readable and safe to show.

1. **Stream** the file once. Never load it all into memory.
2. **Length filter**: keep reviews whose `text` has 20 to 200 words. Short ones ("Good") give the
   NLP nothing to find; very long ones crowd the page.
3. **English only**: the Hugging Face card is tagged `language: en`, but individual reviews can
   still be in other languages. Keep a review only if most characters are ASCII and it contains
   several English stopwords. A language-detection package is optional.
4. **Balance by rating**: 60 reviews for each star value from 1 to 5. Raw Amazon ratings lean
   heavily to 5 stars, and a balanced sample lets the app show sentiment against rating fairly.
5. **Random and repeatable**: use reservoir sampling per star bucket with a fixed seed, so the
   sample is not just the first lines of the file and can be rebuilt.
6. **Clean**: drop duplicates by exact text, strip HTML such as `<br />`, drop reviews with
   empty titles or text.
7. **Write** `data/reviews_sample.json` and commit it. The Netlify build reads this file. The
   build never downloads the full dataset.

State in the app that the sample is balanced on purpose and is not Amazon's real rating mix.

## Privacy handling

- `user_id` is removed in the sampling script, before anything is saved. The raw file is never
  committed (add it to `.gitignore`).
- `asin`, `parent_asin` and `images` are also removed. Image URLs point to photos uploaded by
  reviewers.
- Each sampled review gets a new local ID (`r001` to `r300`) that cannot be linked back.
- Reviews are free text and can contain names, emails or order details. Scan the 300 sampled
  reviews by hand or with a simple pattern check for emails and phone numbers, and replace any
  that fail.
- The "Analyze your own review" box runs in the visitor's browser. Nothing is sent to a server.

## Licence and terms: what the sources actually say

**No licence is stated.** Checked on 2026-11-30:

- The project site (amazon-reviews-2023.github.io) has no licence, terms of use or usage
  restriction section. Its sections are Introduction, What's New, Citation, Basic Statistics,
  Quick Start, Data Fields and Contact Us.
- The Hugging Face dataset card has no `license` key in its metadata (the keys present are
  `language`, `tags`, `size_categories`, `dataset_info`, `configs`), and the card text does not
  mention a licence or terms.
- The only related wording is under "Contact Us": "For research collaborations or other
  questions, please email yphou AT ucsd.edu."

What this means for the project:

- Do not write "MIT", "CC BY" or any other licence in the report. None is given.
- Not checked: the GitHub repo (hyp1231/AmazonReviews2023) and the paper's text for a licence
  statement. Check those two before the final report if a licence line is required.
- The review text was written by Amazon customers. No source read here grants permission to
  republish it. Using a small sample for a class project with a citation is common practice, but
  that is a judgement call, not a stated permission. Keep the sample small, cite the dataset on
  the site, do not offer the data as a download, and ask the instructor if in doubt.

## How to cite

The project site and the Hugging Face card give the same BibTeX:

```bibtex
@article{hou2024bridging,
  title={Bridging Language and Items for Retrieval and Recommendation},
  author={Hou, Yupeng and Li, Jiacheng and He, Zhankui and Yan, An and Chen, Xiusi and McAuley, Julian},
  journal={arXiv preprint arXiv:2403.03952},
  year={2024}
}
```

Plain-text line for the site footer:

> Review data: Amazon Reviews 2023, McAuley Lab, UC San Diego. Hou et al., "Bridging Language
> and Items for Retrieval and Recommendation", arXiv:2403.03952, 2024.

## Sources

- https://amazon-reviews-2023.github.io/
- https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023
- https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/raw/main/README.md
- https://discuss.huggingface.co/t/dataset-scripts-are-no-longer-supported/163891 (search result excerpt read, not the full thread)
- https://arxiv.org/abs/2403.03952 (cited by the dataset site; the paper itself was not opened)
