---
name: run-build-pipeline
description: "Run the whole build locally exactly as Netlify will."
---

# Run build pipeline

Run the whole build locally exactly as Netlify will.

## Steps
1. `pip install -r requirements.txt`
2. `python pipeline/build.py`
3. `python -m pytest -q`, then serve `site/` and open it.

## Check
The build prints 'done' and `site/data/summary.json` exists.

## Shared by
`build-pipeline-engineer`, `netlify-engineer`, `qa-engineer`, `orchestrator`
