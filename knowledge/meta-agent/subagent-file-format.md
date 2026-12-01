# Subagent file format (.claude/agents/*.md)

Notes from the official Claude Code documentation, "Create custom subagents" (code.claude.com/docs/en/sub-agents), read 2026-11-30.

## The format

"Subagent files use YAML frontmatter for configuration, followed by the system prompt in Markdown":

```markdown
---
name: code-reviewer
description: Reviews code for quality and best practices
tools: Read, Glob, Grep
model: sonnet
---

You are a code reviewer. When invoked, analyze the code and provide
specific, actionable feedback on quality, security, and best practices.
```

- The frontmatter sits "between `---` markers at the top of its file". The opening `---` must be the first line of the file.
- The Markdown after the closing `---` "becomes the system prompt that guides the subagent's behavior."
- "Subagents receive this system prompt plus basic environment details like the working directory, not the Claude Code system prompt."
- "Only `name` and `description` are required."
- "Multi-word field names use camelCase, such as `maxTurns` and `disallowedTools`, and must match the table exactly: Claude Code ignores a field it doesn't recognize without reporting an error." A typo in a field name fails silently.

## Location

Project agents go in `.claude/agents/`, one `.md` file per agent. The folder is scanned recursively. "The filename doesn't have to match" the `name`, but keep them the same for clarity (`.claude/agents/nltk-expert.md` with `name: nltk-expert`). Claude Code watches the folder and picks up changes within a few seconds, with no restart.

## Frontmatter reference (full table from the docs)

| Field | Required | Description |
| --- | --- | --- |
| `name` | Yes | "Unique identifier of at most 256 characters, such as `code-reviewer` or `reviewer-v2`." Cannot contain `:`. Cannot start with `-`. |
| `description` | Yes | "When Claude should delegate to this subagent" |
| `tools` | No | Tools the subagent can use, "as a comma-separated string such as `Read, Grep, Bash` or a YAML list. Inherits every tool available to subagents if omitted." "To preload Skills into context, use the `skills` field rather than listing `Skill` here". |
| `disallowedTools` | No | "Tools to deny, removed from inherited or specified list. Same format as `tools`." |
| `model` | No | "`sonnet`, `opus`, `haiku`, `fable`, a full model ID such as `claude-opus-5-5`, or `inherit`." |
| `permissionMode` | No | "`default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, `plan`, or `manual` as an alias for `default`." |
| `maxTurns` | No | "Maximum number of agentic turns before the subagent stops." |
| `autoCompactWindow` | No | Lowers the auto-compact window for this subagent to a token count of `100000` or more. |
| `skills` | No | "Skills to preload into the subagent's context at startup. The full skill content is injected, not only the description. Subagents can still invoke unlisted project, user, and plugin skills through the Skill tool". |
| `mcpServers` | No | MCP servers available to this subagent: a configured server name, or an inline definition. |
| `hooks` | No | "Lifecycle hooks scoped to this subagent." |
| `memory` | No | "Persistent memory scope: `user`, `project`, or `local`. Enables cross-session learning". |
| `background` | No | "Set to `true` to keep this subagent in the background even when Claude asks to wait for it." |
| `omitClaudeMd` | No | "Set to `true` to start this subagent without the user, project, and local CLAUDE.md files in its initial context". |
| `effort` | No | "Effort level when this subagent is active... Options: `low`, `medium`, `high`, `xhigh`, `max`; available levels depend on the model." |
| `isolation` | No | "Set to `worktree` to run the subagent in a temporary git worktree". |
| `color` | No | "Accepts `red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink`, or `cyan`". |
| `initialPrompt` | No | "Auto-submitted as the first user turn when this agent runs as the main session agent (via `--agent` or the `agent` setting)." |
| `experimental` | No | Map of experimental options, for example `cacheTtl: 5m` or `1h`. |

Some fields need a recent Claude Code version (the docs name v2.1.271 for `omitClaudeMd`, and v2.1.296 for `autoCompactWindow`). `hooks`, `mcpServers`, and `permissionMode` are ignored for plugin subagents.

## tools and disallowedTools

- If `tools` is omitted, the subagent inherits every tool available to subagents.
- "To restrict tools, use the `tools` field as an allowlist or the `disallowedTools` field as a denylist. If both are set, `disallowedTools` is applied first, then `tools` is resolved against the remaining pool. A tool listed in both is removed."
- A read-only expert still needs `Read`, `Grep`, and `Glob` to read its knowledge folder.
- A restricted list that includes `Bash` is not read-only: the subagent "can still change files through Bash".
- If no entry in `tools` resolves to a real tool, the subagent usually fails to launch.
- To stop a subagent from invoking skills, omit `Skill` from `tools` or add it to `disallowedTools`.
- To stop a subagent from spawning subagents, omit `Agent` from `tools` or add it to `disallowedTools`.

## Wiring an agent to skills

Use the `skills` field with a YAML list of skill names:

```markdown
---
name: api-developer
description: Implement API endpoints following team conventions
skills:
  - api-conventions
  - error-handling-patterns
---

Implement API endpoints. Follow the conventions and patterns from the preloaded skills.
```

- "The full content of each listed skill is injected into the subagent's context at startup, up to the first 32 distinct names in the list."
- "This field controls which skills are preloaded, not which skills the subagent can access: without it, the subagent can still discover and invoke project, user, and plugin skills through the Skill tool during execution."
- "You can't preload skills that set `disable-model-invocation: true`".
- "If a listed skill is missing or disabled... Claude Code skips it and logs a warning to the debug log." A wrong skill name does not raise a visible error.

## Files that Claude Code skips

A file in `.claude/agents/` is skipped when:

- It has no `name`: "Claude Code treats the file as documentation kept beside your agents."
- The opening `---` is not the first line.
- The `name` starts with `-`, contains `:`, or is longer than 256 characters.
- It has a `name` but no `description`.
- The YAML does not parse.

Skips are reported only in the debug log (`claude --debug`). `claude plugin validate .claude/agents` finds files whose frontmatter does not parse.

## Writing the description

- Claude uses the description to decide when to delegate. Say what the agent does and when to use it.
- "To encourage proactive delegation, include phrases like 'use proactively'".
- Keep it short. Combined custom descriptions above 15,000 tokens cause a startup warning. Put detail in the body, "which only loads when that subagent runs."

## Template for a PixelPulse expert (project example)

```markdown
---
name: netlify-engineer
description: Netlify hosting expert for PixelPulse. Use for netlify.toml, Python version at build time, headers, redirects, and deploy problems.
tools: Read, Grep, Glob, Edit, Write, Bash
model: inherit
skills:
  - netlify-deploy-check
---

You are the Netlify engineer for PixelPulse, a static site whose data is built by Python at Netlify build time.

Before you answer, read every file in knowledge/netlify-engineer/.
Cite the knowledge file you used. If the notes do not cover the question, say so.
...
```

The skill name and tool list are examples. The body must tell the agent to read its knowledge folder, because a subagent starts with a fresh context.

## Checklist for each of the 13 agent files

1. Starts with `---` on line 1.
2. `name` is unique, lowercase with hyphens, and equal to the file name.
3. `description` says when to delegate.
4. `tools` is as small as the job allows.
5. Every name under `skills` matches an existing `.claude/skills/<name>/` folder.
6. The body names the knowledge folder to read first.
7. Field names are spelled exactly as in the table.

## Sources

- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
