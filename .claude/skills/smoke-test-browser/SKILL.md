---
name: smoke-test-browser
description: "Check the built site in a real browser."
---

# Smoke test browser

Check the built site in a real browser.

## Steps
1. Serve `site/` over HTTP (not file://).
2. Load the page, check for console errors and that every panel has content.
3. Run the live box and check a result appears.

## Check
No console errors on desktop and phone widths.

## Shared by
`qa-engineer`, `pyodide-engineer`, `frontend-engineer`
