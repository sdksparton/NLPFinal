---
name: render-displacy
description: "Produce displaCy entity and dependency renders to embed in a static page."
---

# Render displacy

Produce displaCy entity and dependency renders to embed in a static page.

## Steps
1. `displacy.render(doc, style='ent', page=False)` with a colour for every custom label.
2. `style='dep'` with `compact=True` for one short sentence.
3. Save the markup in the build JSON; the page inserts it as is.

## Check
The render shows custom labels in colour and fits on a phone with horizontal scroll.

## Shared by
`spacy-expert`, `frontend-engineer`
