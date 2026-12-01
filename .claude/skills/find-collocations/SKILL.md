---
name: find-collocations
description: "Find two-word key phrases with NLTK's BigramCollocationFinder."
---

# Find collocations

Find two-word key phrases with NLTK's BigramCollocationFinder.

## Steps
1. Build the finder with `from_documents`, one token list per review.
2. `apply_freq_filter(3)`, then filter stopwords.
3. Rank with `BigramAssocMeasures().likelihood_ratio`.

## Check
No phrase is made of the last word of one review and the first word of the next.

## Shared by
`nltk-expert`
