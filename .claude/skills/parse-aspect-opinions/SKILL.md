---
name: parse-aspect-opinions
description: "Link an opinion adjective to the noun it describes with the dependency parse, then score it. This is the step that needs both libraries."
---

# Parse aspect opinions

Link an opinion adjective to the noun it describes with the dependency parse, then score it. This is the step that needs both libraries.

## Steps
1. spaCy: find `amod` adjectives and `nsubj` + `acomp` pairs; follow `conj` and `neg`.
2. Build the aspect name from the noun's lemma plus `compound` words on its left.
3. NLTK: score the opinion phrase with VADER and drop pairs that score exactly zero.

## Check
'The battery life is terrible.' gives aspect 'battery life', opinion 'terrible', a negative score.

## Shared by
`spacy-expert`, `nltk-expert`, `nlp-evaluator`
