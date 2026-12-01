---
name: pin-dependencies
description: "Pin exact versions so every build is the same and nothing unexpected is installed."
---

# Pin dependencies

Pin exact versions so every build is the same and nothing unexpected is installed.

## Steps
1. Pin `nltk` and `spacy` with `==`.
2. Install the spaCy model from the official GitHub release wheel with its sha256.
3. Keep NLTK equal to the version Pyodide ships.

## Check
`pip check` reports no broken requirements.

## Shared by
`build-pipeline-engineer`, `netlify-engineer`
