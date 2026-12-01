# PixelPulse delegation playbook

PROJECT-SPECIFIC. This file is not taken from any documentation. It is the plan for which agent owns which part of PixelPulse and in what order the work depends on other work. The mechanics it relies on (delegation, parallel runs, chaining) are in `subagents.md`, from the official Claude Code docs. File and folder names below are placeholders until the owning agent fixes them.

## The project in one paragraph

PixelPulse is a Video Game Review Analyzer. It is a static site on Netlify made of plain HTML, CSS, and JS. Python runs NLTK and spaCy at Netlify build time over about 300 video game reviews and writes static JSON into the publish folder. NLTK also runs live in the browser through Pyodide for the "Analyze your own review" box.

## Who owns what

| Agent | Owns | Main outputs | Does not own |
| --- | --- | --- | --- |
| orchestrator | The plan, task order, hand-offs, final integration check | Task list, status notes | Writing feature code |
| meta-agent | The agent team itself | `.claude/agents/*.md`, `.claude/skills/*/SKILL.md` | Project code |
| dataset-curator | The review dataset | The data file (about 300 reviews), field list, source and license note | Analysis |
| nltk-expert | NLTK methods | Tokenizing, VADER sentiment, label thresholds, the list of NLTK data resources. Code that runs both at build time and in Pyodide. | Browser loading |
| spacy-expert | spaCy methods | Entity and phrase extraction with `en_core_web_sm`, build time only | Anything in the browser |
| build-pipeline-engineer | The build script | `build.py`, `requirements.txt`, the JSON contract, the NLTK data zip for the browser | Hosting settings |
| pyodide-engineer | Python in the browser | Pyodide loader, package and data loading, the JS-to-Python bridge | Page layout |
| frontend-engineer | The page | `index.html`, CSS, JS that fetches JSON and wires the analyze box | Chart design decisions |
| data-viz-designer | The charts | Chart types, inline SVG chart code or specs, color tokens | Data computation |
| netlify-engineer | Hosting | `netlify.toml`, Python version pin, headers, deploy checks | Build script logic |
| qa-engineer | Tests | pytest tests, Playwright smoke test, the test checklist results | Fixing the bugs it finds |
| nlp-evaluator | Quality of the NLP | Agreement of labels with star ratings, error examples, limits | Changing the methods |
| technical-writer | Words | `README.md`, on-page help text, the methods and limits section | Inventing results |

## Shared contracts

A contract is a decision that more than one agent depends on. One agent owns each. Others ask before changing it.

| Contract | Owner | Readers |
| --- | --- | --- |
| Dataset fields (id, text, title, rating, and so on) | dataset-curator | nltk-expert, spacy-expert, build-pipeline-engineer |
| Sentiment label thresholds | nltk-expert | build-pipeline-engineer, pyodide-engineer, nlp-evaluator, technical-writer |
| JSON file names, keys, and types | build-pipeline-engineer | frontend-engineer, data-viz-designer, qa-engineer |
| NLTK version line and data zip location | build-pipeline-engineer with pyodide-engineer | nltk-expert, netlify-engineer |
| Publish folder name and build command | build-pipeline-engineer | netlify-engineer, qa-engineer, technical-writer |
| Element ids, labels, and button names | frontend-engineer | pyodide-engineer, qa-engineer |
| Color tokens | data-viz-designer | frontend-engineer |

## Order of dependencies

```
Phase 0  meta-agent (agent and skill files)
Phase 1  dataset-curator
Phase 2  nltk-expert  ||  spacy-expert            (parallel, both read the dataset)
Phase 3  build-pipeline-engineer                  (needs phases 1 and 2; fixes the JSON contract)
Phase 4  frontend-engineer || data-viz-designer || pyodide-engineer || netlify-engineer
                                                  (parallel, all read the phase 3 contracts)
Phase 5  qa-engineer || nlp-evaluator             (parallel, need a working build and page)
Phase 6  fixes, routed to the owner of each bug
Phase 7  technical-writer                         (needs real numbers from phase 5)
Phase 8  netlify-engineer deploy check, then qa-engineer smoke test on the live URL
```

Why this order:

- Nothing can be analyzed before the dataset exists and its fields are fixed.
- The build script wraps the NLTK and spaCy functions, so those come first.
- The page, the charts, and the hosting config all read the JSON contract and the publish folder name. They can start as soon as phase 3 publishes a sample JSON file, even before the full build is finished.
- The pyodide-engineer needs the nltk-expert's analysis function and the data zip location, not the full build.
- The README needs measured numbers. The technical-writer may draft the structure earlier, but fills in results last.

## What can run in parallel

Safe together (different files, no shared output):

- nltk-expert and spacy-expert.
- frontend-engineer, data-viz-designer, pyodide-engineer, and netlify-engineer, once the contracts exist. The data-viz-designer and frontend-engineer both touch the page, so give them separate files (for example `charts.js` and `app.js`).
- qa-engineer and nlp-evaluator.

Never together:

- Two agents editing the same file.
- An agent and the owner of a contract it reads, while that contract is changing.

## What to put in every delegation message

A subagent starts with a fresh context and does not see this conversation. Every hand-off states:

1. The goal in one sentence.
2. The exact files to read and the exact files it may write.
3. The contracts it must follow (paste the JSON shape or the ids, do not refer to "what we agreed").
4. What it must not touch.
5. How to verify the work (the command to run).
6. The report format: what changed, files touched, what was verified with which command, open questions.

Tell each expert to read its own `knowledge/<agent-name>/` folder first.

## Routing rules

| Situation | Send to |
| --- | --- |
| A test fails | The owner of the failing part, with the test output. Then back to qa-engineer to re-run. |
| The Netlify build fails on install | netlify-engineer first (Python version, cache), then build-pipeline-engineer (`requirements.txt`). |
| The Netlify build fails in the script | build-pipeline-engineer. |
| A chart shows wrong numbers | build-pipeline-engineer if the JSON is wrong, data-viz-designer if the drawing is wrong. Check the JSON first. |
| The browser score differs from the build score | nltk-expert and pyodide-engineer together (version or data mismatch). |
| The live analyze box fails to load | pyodide-engineer. |
| Sentiment labels look wrong | nlp-evaluator to measure, nltk-expert to change. |
| A new agent or skill is needed, or an agent misbehaves | meta-agent. |
| The wording is unclear or the README is out of date | technical-writer. |

## Definition of done

1. `python build.py` passes locally from a fresh virtual environment and on Netlify.
2. The fast pytest run passes. The browser smoke test passes locally and on the live URL.
3. The live site shows the charts with no console errors.
4. The "Analyze your own review" box returns a result for a positive and a negative sample.
5. The README commands work as written, and every number in it has a source.
6. Every agent's knowledge folder has notes with a Sources list.

## Sources

Project-specific file. The delegation mechanics come from:

- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
