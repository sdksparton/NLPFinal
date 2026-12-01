---
name: write-static-json
description: "Write compact, stable JSON the frontend can read without a server."
---

# Write static json

Write compact, stable JSON the frontend can read without a server.

## Steps
1. One summary file and one reviews file.
2. `json.dumps(..., ensure_ascii=False, separators=(',', ':'))`.
3. Never rename a key without telling the frontend engineer.

## Check
The page loads with no undefined values.

## Shared by
`build-pipeline-engineer`, `frontend-engineer`
