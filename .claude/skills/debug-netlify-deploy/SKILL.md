---
name: debug-netlify-deploy
description: "Find and route the cause of a failed deploy."
---

# Debug netlify deploy

Find and route the cause of a failed deploy.

## Steps
1. Open the deploy log and find the first error line.
2. Reproduce it locally with a fresh virtual environment.
3. Hand it to the owner of the failing step with the line quoted.

## Check
The next push deploys green.

## Shared by
`netlify-engineer`, `orchestrator`
