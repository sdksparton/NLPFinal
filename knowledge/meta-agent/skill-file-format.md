# Skill file format (.claude/skills/<name>/SKILL.md)

Notes from the official Claude Code documentation, "Extend Claude with skills" (code.claude.com/docs/en/skills), read 2026-11-30.

## What a skill is

"Skills extend what Claude can do. Create a `SKILL.md` file with instructions, and Claude adds it to its toolkit. Claude uses skills when relevant, or you can invoke one directly with `/skill-name`."

"Unlike CLAUDE.md content, a skill's body loads only when it's used, so long reference material costs almost nothing until you need it."

Claude Code skills follow the Agent Skills open standard (agentskills.io) and add extra features.

## The format

"Every skill needs a `SKILL.md` file with two parts: YAML frontmatter between `---` markers that tells Claude when to use the skill, and markdown content with the instructions Claude follows when the skill runs."

```markdown
---
name: my-skill
description: What this skill does
disable-model-invocation: true
allowed-tools: Read Grep
---

Your skill instructions here...
```

- "All fields are optional. Only `description` is recommended so Claude knows when to use the skill."
- "Field names use lowercase words separated by hyphens, except `when_to_use`." Note the difference from subagent files, which use camelCase.
- "A field name must match the table exactly, hyphens included: Claude Code ignores a field it doesn't recognize without reporting an error."
- "Claude Code reads the frontmatter only when the opening `---` is the file's first line."
- If the YAML does not parse, the skill still loads with no fields set, so Claude cannot match it by description.

## Where skills live

| Location | Path | Loads in |
| --- | --- | --- |
| Enterprise | `.claude/skills/<skill-name>/SKILL.md` in the managed settings directory | All users in the organization |
| Personal | `~/.claude/skills/<skill-name>/SKILL.md` | All your projects on this machine |
| Project | `.claude/skills/<skill-name>/SKILL.md` | Sessions in this repository |
| Plugin | `<plugin>/skills/<skill-name>/SKILL.md` | Where the plugin is enabled, as `/plugin-name:skill-name` |

For PixelPulse, use the project location and commit it. Each skill is a folder. The file inside must be named `SKILL.md`. Do not name a skill folder `synced` or `anthropic-skills`. Those names are reserved.

Older `.claude/commands/*.md` files still work, but "Prefer a skill for new work".

## Frontmatter reference (full table from the docs)

| Field | Required | Description |
| --- | --- | --- |
| `name` | No | "Command name shown in the `/` menu. Defaults to the directory name." |
| `description` | Recommended | "What the skill does and when to use it. Claude uses this to decide when to apply the skill. If omitted, uses the first non-empty line of the markdown content." |
| `when_to_use` | No | "Additional context for when Claude should invoke the skill, such as trigger phrases or example requests." |
| `argument-hint` | No | "Hint shown during autocomplete to indicate expected arguments. Example: `[issue-number]`". |
| `arguments` | No | Named positional arguments for `$name` substitution in the skill content. |
| `disable-model-invocation` | No | "Set to `true` to prevent Claude from automatically loading this skill." Also prevents preloading into subagents. Default: `false`. |
| `user-invocable` | No | "Set to `false` when only Claude should invoke the skill". Default: `true`. |
| `allowed-tools` | No | "Tools Claude can use without asking permission during the turn that invokes this skill." Space-separated or comma-separated string, or a YAML list. |
| `disallowed-tools` | No | "Tools removed from Claude's available pool while this skill is active." |
| `model` | No | Model for the turn when the skill is run with `/name`. Accepts `/model` values, or `inherit`. |
| `effort` | No | Effort level: `low`, `medium`, `high`, `xhigh`, `max`. |
| `context` | No | "Set to `fork` to run in a forked subagent context." |
| `agent` | No | "Which subagent type to use when `context: fork` is set." |
| `background` | No | "Only applies with `context: fork`. Set to `false` to wait for the forked subagent's result". Default: `true`. |
| `hooks` | No | Hooks registered when the skill is invoked. |
| `paths` | No | "Glob patterns for the files that activate this skill." |
| `shell` | No | Shell for inline commands: `bash` (default) or `powershell`. |
| `metadata` | No | Free-form YAML map for your own data. Claude Code does not act on it. |
| `license` | No | Part of the Agent Skills spec. Accepted, not acted on. |
| `compatibility` | No | Part of the Agent Skills spec. A string of up to 500 characters. Accepted, not acted on. |

The combined `description` and `when_to_use` text "is truncated at 1,536 characters in the skill listing". Put the key use case first.

## How skills are discovered and invoked

- "In a regular session, skill descriptions are loaded into context so Claude knows what's available, but full skill content only loads when invoked."
- Claude invokes a skill by itself when the request matches the description.
- A person invokes it by typing `/skill-name` at the start of a message. Arguments follow the name: `/deploy staging`. The text is available in the body as `$ARGUMENTS`.
- The command name is the frontmatter `name`, or the folder name when `name` is not set. The folder name also works.

Who can invoke (table from the docs):

| Frontmatter | You can invoke | Claude can invoke | When loaded into context |
| --- | --- | --- | --- |
| (default) | Yes | Yes | Description in context, full skill loads when invoked |
| `disable-model-invocation: true` | Yes | Not on its own | Description not in context, full skill loads when invoked |
| `user-invocable: false` | No | Yes | Description in context, full skill loads when invoked |

Once invoked, "the rendered `SKILL.md` content enters the conversation as a single message and stays there across later turns." So: "Keep the body itself concise... every line is a recurring token cost."

## Supporting files

```
my-skill/
├── SKILL.md (required - overview and navigation)
├── reference.md (detailed API docs - loaded when needed)
├── examples.md (usage examples - loaded when needed)
└── scripts/
    └── helper.py (utility script - executed, not loaded)
```

"Reference supporting files from `SKILL.md` so Claude knows what each file contains and when to load it".

## How a subagent preloads skills

In the subagent file (`.claude/agents/<agent>.md`), list skill names under `skills`:

```markdown
---
name: api-developer
description: Implement API endpoints following team conventions
skills:
  - api-conventions
  - error-handling-patterns
---
```

- "Subagents with preloaded skills work differently: the full skill content is injected at startup."
- Up to the first 32 distinct names are injected.
- A skill with `disable-model-invocation: true` cannot be preloaded.
- Without the `skills` field, a subagent can still find and invoke skills through the Skill tool, unless `Skill` is removed from its tools.
- Use the skill's command name (the folder name, or the frontmatter `name`) in the list. The docs example lists plain skill names. They do not spell out the matching rule, so keep the folder name and `name` identical to be safe.

The reverse direction is `context: fork` in a skill, which runs the skill inside a subagent:

| Approach | System prompt | Task | Also loads |
| --- | --- | --- | --- |
| Skill with `context: fork` | From agent type | SKILL.md content | CLAUDE.md, per the agent's startup context |
| Subagent with `skills` field | Subagent's markdown body | Claude's delegation message | Preloaded skills + CLAUDE.md |

With `context: fork`, the `agent` field picks the subagent type: a built-in agent (`Explore`, `Plan`, `general-purpose`) or any custom subagent from `.claude/agents/`. "If omitted, uses `general-purpose`." It "only makes sense for skills with explicit instructions", not for pure reference content.

## Template for a PixelPulse skill (project example)

`.claude/skills/netlify-deploy-check/SKILL.md`:

```markdown
---
name: netlify-deploy-check
description: Checks that PixelPulse is ready to deploy to Netlify. Use before pushing to main or when a Netlify build fails.
---

1. Read netlify.toml. Confirm [build] command, publish, and PYTHON_VERSION.
2. Confirm requirements.txt is at the repo root and every line is pinned.
3. Run the build command locally. Stop and report if it exits non-zero.
4. Confirm the publish folder contains index.html and the data JSON files.
5. Report each check as pass or fail with the evidence.
```

For knowledge-style skills that a subagent preloads, do not set `disable-model-invocation: true`. Consider `user-invocable: false`, so the skill does not show up in the `/` menu.

## Checklist for each skill

1. The path is exactly `.claude/skills/<name>/SKILL.md`.
2. Line 1 is `---`.
3. `description` says what the skill does and when to use it, with the key use case first.
4. Field names are hyphenated (`disable-model-invocation`, `allowed-tools`).
5. The body is short and gives instructions, not narration.
6. Every agent that lists the skill under `skills` uses the exact name.
7. After creating it, ask "What skills are available?" to confirm that it loaded.

## Sources

- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/sub-agents
