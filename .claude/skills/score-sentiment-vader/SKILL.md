---
name: score-sentiment-vader
description: "Score the sentiment of a review, sentence or short phrase with NLTK's VADER."
---

# Score sentiment vader

Score the sentiment of a review, sentence or short phrase with NLTK's VADER.

## Steps
1. Call `SentimentIntensityAnalyzer().polarity_scores(text)` on the raw text.
2. Label: compound >= 0.05 positive, <= -0.05 negative, otherwise neutral.
3. Create the analyzer once and reuse it.

## Check
'not good' scores below zero and 'good' scores above zero.

## Shared by
`nltk-expert`, `nlp-evaluator`, `pyodide-engineer`
