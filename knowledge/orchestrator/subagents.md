# Subagents in Claude Code

Notes from the official Claude Code documentation, "Create custom subagents" (code.claude.com/docs/en/sub-agents), read 2026-11-30.

## What a subagent is

"Subagents are specialized AI assistants that handle specific types of tasks." "Each subagent runs in its own context window with a custom system prompt, specific tool access, and independent permissions."

"When Claude encounters a task that matches a subagent's description, it delegates to that subagent, which works independently and returns results."

Why use them (from the docs):

- "Preserve context by keeping exploration and implementation out of your main conversation"
- "Enforce constraints by limiting which tools a subagent can use"
- "Reuse configurations across projects with user-level subagents"
- "Specialize behavior with focused system prompts for specific domains"
- "Control costs by routing tasks to faster, lower-cost models like Haiku"

Subagents send their own requests, which count toward the same usage limits as the main conversation.

## Where project agents live

| Location | Scope | Priority |
| --- | --- | --- |
| Managed settings | Organization-wide | 1 (highest) |
| `--agents` CLI flag | Current session | 2 |
| `.claude/agents/` | Current project | 3 |
| `~/.claude/agents/` | All your projects | 4 |
| Plugin's `agents/` directory | Where the plugin is enabled | 5 (lowest) |

- "Project subagents (`.claude/agents/`) are ideal for subagents specific to a codebase. Check them into version control".
- `.claude/agents/` is scanned recursively. Subfolders are allowed. "identity comes only from the `name` frontmatter field."
- Claude Code watches the folder. An added or edited file is picked up "within a few seconds", and "the next delegation uses the updated definition, with no restart needed."
- When two definitions share a name, the higher-priority location wins. Keep names unique.

## The file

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

"The frontmatter defines the subagent's metadata and configuration. The body becomes the system prompt that guides the subagent's behavior. Subagents receive this system prompt plus basic environment details like the working directory, not the Claude Code system prompt."

## The four main frontmatter fields

"Only `name` and `description` are required."

| Field | Required | Description (from the docs) |
| --- | --- | --- |
| `name` | Yes | "Unique identifier of at most 256 characters, such as `code-reviewer`". The filename does not have to match. Names cannot contain `:`. |
| `description` | Yes | "When Claude should delegate to this subagent" |
| `tools` | No | Tools the subagent can use, "as a comma-separated string such as `Read, Grep, Bash` or a YAML list. Inherits every tool available to subagents if omitted." |
| `model` | No | "`sonnet`, `opus`, `haiku`, `fable`, a full model ID such as `claude-opus-5-5`, or `inherit`." |

The docs also list `disallowedTools`, `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `background`, `effort`, `isolation`, `color`, and more. The full table is in the meta-agent folder (`subagent-file-format.md`).

Model choice: "By default, a subagent you define runs on the same model as the conversation that starts it." The order is: the per-invocation `model` parameter, then the `model` field in the definition, then the `CLAUDE_CODE_SUBAGENT_MODEL` environment variable, then the main conversation's model.

## How delegation works

Automatic: "Claude automatically delegates tasks based on the task description in your request, the `description` field in subagent configurations, and current context. To encourage proactive delegation, include phrases like 'use proactively' in your subagent's description field."

Explicit, in three ways:

- Natural language: `Use the test-runner subagent to fix failing tests`. "Claude decides whether to delegate".
- @-mention: `@"code-reviewer (agent)" look at the auth changes`, or typed by hand as `@agent-<name>`. This "tells Claude to run the subagent for one task".
- Whole session: `claude --agent code-reviewer`, or `"agent": "code-reviewer"` in `.claude/settings.json`.

Descriptions cost context. When the combined descriptions of custom subagents exceed 15,000 tokens, Claude Code shows a startup warning. Keep each description short and put the detail in the body.

## What a subagent starts with

"Each subagent starts with a fresh, isolated context window. It doesn't see your conversation history, the skills you've already invoked, or the files Claude has already read. Claude composes a delegation message that summarizes the task, and the subagent works from there."

Initial context: its own system prompt, the task message, the CLAUDE.md files, a git status snapshot, and the "full content of any skill named in the agent's `skills` field."

For the orchestrator this means the delegation message must carry everything: the goal, the exact files, the constraints, and the expected format of the answer. A subagent cannot ask "what did we decide earlier?"

## Parallel runs

"For independent investigations, spawn multiple subagents to work simultaneously":

```
Research the authentication, database, and API modules in parallel using separate subagents
```

"Each subagent explores its area independently, then Claude synthesizes the findings."

Warning from the docs: "Running many subagents that each return detailed results can consume significant context, and each subagent spends tokens of its own while it runs."

Chaining: "For multi-step workflows, ask Claude to use subagents in sequence. Each subagent completes its task and returns results to Claude, which then passes relevant context to the next subagent."

```
Use the code-reviewer subagent to find performance issues, then use the optimizer subagent to fix them
```

Limits:

- "By default, when 20 subagents are running in a session, spawning another with the Agent tool fails with `Concurrent subagent limit reached`". Change it with `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`.
- "By default, a subagent can spawn subagents of its own, up to three layers below the main conversation." Change it with `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`. To stop one subagent from spawning others, "omit `Agent` from its `tools` list or add it to `disallowedTools`."

## Foreground and background

- "Foreground subagents block the main conversation until complete."
- "Background subagents run concurrently while you continue working." Permission prompts appear in the main session and name the subagent that is asking.
- With nothing configured, a subagent that Claude spawns from the main conversation starts in the background.

## When not to delegate

"Use the main conversation when:"

- "The task needs frequent back-and-forth or iterative refinement"
- "Multiple phases share significant context, such as planning, implementation, and testing"
- "You're making a quick, targeted change"
- "Latency matters."

"Use subagents when:"

- "The task produces verbose output you don't need in your main context"
- "You want to enforce specific tool restrictions or permissions"
- "The work is self-contained and can return a summary"

## Rules for this orchestrator (project guidance)

1. Run agents in parallel only when they write different files and neither needs the other's output.
2. Run agents in sequence when one produces a file or contract that the next one reads.
3. Ask for a short report: what changed, which files, what was verified, what is open.
4. Verify the report against the repo before passing it on. A subagent's summary is a claim, not proof.

## Sources

- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
