---
name: evaluate-entities
description: "Measure entity precision on a hand-checked sample."
---

# Evaluate entities

Measure entity precision on a hand-checked sample.

## Steps
1. Take every Nth entity in review order so the sample is not cherry-picked.
2. Record the true label, or none, in `data/ner_gold.json`.
3. Report precision for the model and for the EntityRuler separately, before and after any fix.

## Check
The report states how many entities were checked.

## Shared by
`nlp-evaluator`, `spacy-expert`
