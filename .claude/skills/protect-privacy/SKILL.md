---
name: protect-privacy
description: "Keep personal data out of the repository and the site."
---

# Protect privacy

Keep personal data out of the repository and the site.

## Steps
1. Drop user IDs, product IDs and image links when curating.
2. Publish only the fields the app needs.
3. Test that no ID-shaped string is in the published JSON.

## Check
`tests/test_pipeline.py::test_no_personal_ids_published` passes.

## Shared by
`dataset-curator`, `qa-engineer`, `technical-writer`
