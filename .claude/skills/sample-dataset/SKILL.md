---
name: sample-dataset
description: "Draw a small, balanced, repeatable sample from a large review file."
---

# Sample dataset

Draw a small, balanced, repeatable sample from a large review file.

## Steps
1. Filter by length and language, de-duplicate.
2. Take the same number of reviews per star rating with a fixed seed.
3. Commit the result and record the seed and the filters.

## Check
The sample has exactly 60 reviews per star rating.

## Shared by
`dataset-curator`, `nlp-evaluator`
