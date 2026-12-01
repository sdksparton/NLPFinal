---
name: extract-named-entities
description: "Find people, organizations, places and products with spaCy's NER."
---

# Extract named entities

Find people, organizations, places and products with spaCy's NER.

## Steps
1. Run `nlp.pipe(texts)` and read `doc.ents`.
2. Keep `ent.text`, `ent.label_`, `ent.start_char`, `ent.end_char`.
3. Record whether the entity came from the ruler (`ent.ent_id_` is set) or the model.

## Check
Character offsets cut the exact entity text out of the review.

## Shared by
`spacy-expert`, `nlp-evaluator`
