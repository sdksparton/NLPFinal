---
name: extract-noun-chunks
description: "List what people talk about using spaCy noun chunks."
---

# Extract noun chunks

List what people talk about using spaCy noun chunks.

## Steps
1. Loop over `doc.noun_chunks`.
2. Keep chunks whose root is a noun, drop pronouns and vague nouns.
3. Use the root's lemma so 'controllers' and 'controller' count together.

## Check
The top chunks are things, not words like 'it' or 'lot'.

## Shared by
`spacy-expert`
