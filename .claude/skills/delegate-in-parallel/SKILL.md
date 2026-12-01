---
name: delegate-in-parallel
description: "Split a job and start every expert whose inputs are ready at the same time."
---

# Delegate in parallel

Split a job and start every expert whose inputs are ready at the same time.

## Steps
1. List the parts and their owners.
2. Draw the dependencies; start everything with no unmet dependency together.
3. Give each brief a goal, owned files, files not to touch and a definition of done.

## Check
No expert waits for work it does not depend on.

## Shared by
`orchestrator`
