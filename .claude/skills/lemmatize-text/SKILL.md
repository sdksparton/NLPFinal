---
name: lemmatize-text
description: "Reduce words to their dictionary form with spaCy so counts are fair."
---

# Lemmatize text

Reduce words to their dictionary form with spaCy so counts are fair.

## Steps
1. Read `token.lemma_`.
2. Filter by `token.pos_` to count adjectives and verbs separately.
3. Skip stop words and non-alphabetic tokens.

## Check
'played' and 'playing' count as 'play'.

## Shared by
`spacy-expert`
