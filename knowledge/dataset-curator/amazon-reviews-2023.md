# Amazon Reviews 2023

## What it is

Project page: "This is a large-scale Amazon Reviews dataset, collected in 2023 by McAuley Lab,
and it includes rich features such as: 1. User Reviews (ratings, text, helpfulness votes,
etc.); 2. Item Metadata (descriptions, price, raw image, etc.); 3. Links (user-item / bought
together graphs)."

Headline statistics on the project page:

| #Review | #User | #Item | #R_Token | #M_Token | #Domain | Timespan |
| --- | --- | --- | --- | --- | --- | --- |
| 571.54M | 54.51M | 48.19M | 30.14B | 30.78B | 33 | May'96 - Sep'23 |

(R_Token = tokens in review text, M_Token = tokens in item metadata.)

## The Video_Games category

| Category | #User | #Item | #Rating | #R_Token | #M_Token |
| --- | --- | --- | --- | --- | --- |
| Video_Games | 2.8M | 137.2K | 4.6M | 347.9M | 137.3M |

PixelPulse uses about 300 of these 4.6M reviews. Say "a sample of about 300" everywhere; no
statistic on the site describes the category as a whole.

## Review record fields ("For User Reviews" table, identical on both pages)

| Field | Type | Explanation |
| --- | --- | --- |
| rating | float | Rating of the product (from 1.0 to 5.0). |
| title | str | Title of the user review. |
| text | str | Text body of the user review. |
| images | list | Images that users post after they have received the product. Each image has different sizes (small, medium, large). |
| asin | str | ID of the product. |
| parent_asin | str | Parent ID of the product. Products with different colors, styles, sizes usually belong to the same parent ID. "Please use parent ID to find product meta." |
| user_id | str | ID of the reviewer |
| timestamp | int | Time of the review (unix time) |
| verified_purchase | bool | User purchase verification |
| helpful_vote | int | Helpful votes of the review |

Example record on the Hugging Face card:

```python
{'rating': 5.0,
 'title': 'Such a lovely scent but not overpowering.',
 'text': "This spray is really nice. ...",
 'images': [],
 'asin': 'B00YQ6X8EO',
 'parent_asin': 'B00YQ6X8EO',
 'user_id': 'AGKHLEW2SOWHNMFQIJGBECAF7INQ',
 'timestamp': 1588687728923,
 'helpful_vote': 0,
 'verified_purchase': True}
```

Things to check in the real file before writing the sampler:

- `timestamp` in the example is 13 digits, i.e. **milliseconds**, although the table says
  "unix time". Divide by 1000 before `datetime.fromtimestamp`.
- The example record on the project page uses different key names: `sort_timestamp` and
  `helpful_votes`, while the field table says `timestamp` and `helpful_vote`. Print the keys of
  the first line of the downloaded file and code against what is actually there.
- `rating` is a float (5.0). Convert with `int(r["rating"])` for star buckets.

Item metadata (separate file) has: main_category, title, average_rating, rating_number,
features, description, price, images, videos, store, categories, details, parent_asin,
bought_together. Join reviews to metadata on `parent_asin` to get the game or product title.

## Downloading the raw category file

Format: gzip-compressed JSON Lines (`.jsonl.gz`), one review per line.

Links given for Video_Games:

- Project page:
  `https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/review_categories/Video_Games.jsonl.gz`
  and `.../raw/meta_categories/meta_Video_Games.jsonl.gz`
- Hugging Face card (different host, same paths):
  `https://datarepo.eng.ucsd.edu/mcauley_group/data/amazon_2023/raw/review_categories/Video_Games.jsonl.gz`
  and `.../raw/meta_categories/meta_Video_Games.jsonl.gz`

If one host is down, try the other. The file holds 4.6M reviews, so it is large (size not
stated on the pages read). Stream it; do not load it into memory, and do not commit it.

Loading code from the project page (after decompressing):

```python
import json

file = "Video_Games.jsonl"
with open(file, 'r') as fp:
    for line in fp:
        print(json.loads(line.strip()))
```

Streaming straight from the .gz (standard library, project pattern):

```python
import gzip, json

with gzip.open("Video_Games.jsonl.gz", "rt", encoding="utf-8") as fp:
    for line in fp:
        review = json.loads(line)
```

Hugging Face `datasets` route shown on the card (for the All_Beauty category):

```python
dataset = load_dataset("McAuley-Lab/Amazon-Reviews-2023", "raw_review_All_Beauty", trust_remote_code=True)
```

By the same naming the config would be `raw_review_Video_Games` (inferred, not shown on the
card). It needs `trust_remote_code=True`, which recent `datasets` releases may no longer
support (unverified). The direct .jsonl.gz download avoids the dependency and is the
recommended route for this project.

## Licence and terms: exactly what is stated

- The project page (amazon-reviews-2023.github.io) states **no licence and no terms of use**.
- The Hugging Face dataset card page states **no licence** either, and the Hub API metadata
  that was read showed tags for language and size but **no licence tag**.
- What the authors do ask for is citation (below). Contact given on the card: issues at
  github.com/hyp1231/AmazonReviews2023, or email yphou AT ucsd.edu.

So: do not write "MIT", "CC-BY" or "public domain" anywhere. Write: "The dataset authors do
not state a licence on the project page or the Hugging Face card (checked 2026-11-30). It is
used here for a non-commercial class project, with citation."

Project decisions that follow (ours, not the authors'):

- Do not redistribute the raw file. Publish only the small processed sample needed by the site.
- Link to the project page so readers get the data from the source.
- Drop reviewer identifiers (privacy.md).

## Citation

```bibtex
@article{hou2024bridging,
  title={Bridging Language and Items for Retrieval and Recommendation},
  author={Hou, Yupeng and Li, Jiacheng and He, Zhankui and Yan, An and Chen, Xiusi and McAuley, Julian},
  journal={arXiv preprint arXiv:2403.03952},
  year={2024}
}
```

Plain text for the site footer: Hou, Y., Li, J., He, Z., Yan, A., Chen, X., & McAuley, J.
(2024). Bridging Language and Items for Retrieval and Recommendation. arXiv:2403.03952.

## Sources

- https://amazon-reviews-2023.github.io/
- https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023
- https://huggingface.co/api/datasets/McAuley-Lab/Amazon-Reviews-2023 (card metadata)
