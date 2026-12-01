---
name: load-pyodide
description: "Load Python in the browser only when the visitor asks for it."
---

# Load pyodide

Load Python in the browser only when the visitor asks for it.

## Steps
1. Add the pinned Pyodide script from jsDelivr on first click.
2. `await loadPyodide()`, then `loadPackage('nltk')`.
3. Show a status message for each step.

## Check
The dashboard is usable before Pyodide has loaded.

## Shared by
`pyodide-engineer`, `frontend-engineer`
