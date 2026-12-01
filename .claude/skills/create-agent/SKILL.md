---
name: create-agent
description: "Create a new project subagent file in .claude/agents."
---

# Create agent

Create a new project subagent file in .claude/agents.

## Steps
1. Frontmatter: `name`, `description`, `tools`, `model`, `skills`.
2. Body: the job, the files it owns, its rules.
3. Create its knowledge folder and add it to the roster and the brains table.

## Check
The agent appears in `/agents` and reads its knowledge folder first.

## Shared by
`meta-agent`
