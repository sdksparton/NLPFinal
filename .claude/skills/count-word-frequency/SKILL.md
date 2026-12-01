---
name: count-word-frequency
description: "Count the most common words with NLTK FreqDist. Use for the top-words chart."
---

# Count word frequency

Count the most common words with NLTK FreqDist. Use for the top-words chart.

## Steps
1. Tokenize, lower-case and remove stopwords.
2. Feed the words to `FreqDist` and take `most_common(n)`.
3. Count separately for positive and negative reviews to compare them.

## Check
Counts add up to the number of content words.

## Shared by
`nltk-expert`, `data-viz-designer`
