---
name: write-pytest-tests
description: "Write small tests that pin down each library's behaviour and the build output."
---

# Write pytest tests

Write small tests that pin down each library's behaviour and the build output.

## Steps
1. One behaviour per test, with `parametrize` for tables of cases.
2. Load the spaCy pipeline once in a session fixture.
3. Test the generated JSON as well as the functions.

## Check
`python -m pytest -q` passes after a fresh build.

## Shared by
`qa-engineer`, `build-pipeline-engineer`, `nltk-expert`, `spacy-expert`
