---
name: evaluate-sentiment
description: "Measure VADER against the star ratings."
---

# Evaluate sentiment

Measure VADER against the star ratings.

## Steps
1. Map stars to labels: 1-2 negative, 3 neutral, 4-5 positive.
2. Build the confusion matrix; compute accuracy, precision, recall and F1.
3. Report the 3-star problem separately.

## Check
The matrix adds up to the number of reviews.

## Shared by
`nlp-evaluator`, `nltk-expert`
