---
name: audit-team
description: "Check that agents, skills, knowledge folders and docs all match."
---

# Audit team

Check that agents, skills, knowledge folders and docs all match.

## Steps
1. Every agent file has a knowledge folder with sourced notes.
2. Every skill an agent lists exists, and every skill is used by someone.
3. The roster and brains table match the files.

## Check
`docs/expert-roster.md` lists the same agents and skills as `.claude/`.

## Shared by
`meta-agent`, `orchestrator`
