---
name: tokenize-text
description: "Split review text into sentences and word tokens with NLTK. Use before counting words or showing tokens."
---

# Tokenize text

Split review text into sentences and word tokens with NLTK. Use before counting words or showing tokens.

## Steps
1. Use `sent_tokenize` for sentences and `word_tokenize` for tokens.
2. Both need the `punkt_tab` data package.
3. For counting, keep lower-cased tokens where `str.isalpha()` is true.

## Check
`word_tokenize('Great game, right?')` returns `['Great', 'game', ',', 'right', '?']`.

## Shared by
`nltk-expert`, `pyodide-engineer`, `nlp-evaluator`
