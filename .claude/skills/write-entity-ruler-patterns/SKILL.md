---
name: write-entity-ruler-patterns
description: "Add custom entity labels such as consoles, brands and game series with spaCy's EntityRuler."
---

# Write entity ruler patterns

Add custom entity labels such as consoles, brands and game series with spaCy's EntityRuler.

## Steps
1. Add the ruler with `nlp.add_pipe('entity_ruler', before='ner')`.
2. Write token patterns with `LOWER` for normal names and `ORTH` for short ambiguous ones.
3. Give each pattern an `id` with the canonical name so 'ps5' and 'PlayStation 5' count together.

## Check
'switch weapons' is not tagged as a console; 'my Switch' is.

## Shared by
`spacy-expert`, `dataset-curator`
