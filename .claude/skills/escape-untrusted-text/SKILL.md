---
name: escape-untrusted-text
description: "Treat dataset text and visitor text as data, never as markup or code."
---

# Escape untrusted text

Treat dataset text and visitor text as data, never as markup or code.

## Steps
1. Insert text with `textContent`.
2. Pass visitor text to Python as an argument, never by building a code string.
3. Only build-generated displaCy markup is inserted as HTML.

## Check
A review containing `<script>` is shown as text.

## Shared by
`frontend-engineer`, `qa-engineer`, `pyodide-engineer`
