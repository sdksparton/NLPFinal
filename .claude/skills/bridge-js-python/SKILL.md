---
name: bridge-js-python
description: "Pass text into Pyodide and get JSON back."
---

# Bridge js python

Pass text into Pyodide and get JSON back.

## Steps
1. Define one Python function that returns `json.dumps(result)`.
2. Get it with `pyodide.globals.get` and call it with the text.
3. `JSON.parse` the string on the JavaScript side.

## Check
No Python proxy objects are left alive after the call.

## Shared by
`pyodide-engineer`
