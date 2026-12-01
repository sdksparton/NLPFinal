# Expert roster

The team that designed, built, tested and deployed PixelPulse. Everything runs on Netlify with no outside servers, so the roles are limited to what a static site, a Python build step and Pyodide need.

## Why these roles

- **NLTK expert and spaCy expert** are required: each library gets one owner, so it is always clear which library produced a result.
- **Pyodide engineer** exists because running NLTK in the browser is its own skill (loading, data files, the JavaScript bridge).
- **Build pipeline engineer and Netlify engineer** are separate because one writes the Python that runs at build time and the other makes Netlify run it.
- **NLP evaluator** is separate from the two library experts so nobody grades their own work.
- **No backend developer, no database administrator, no API engineer.** Netlify runs Python only while it builds the site, and the results are saved as static JSON files. There is no server to write and no database to manage.

## Roles

| # | Agent | Name | Job |
|---|---|---|---|
| 1 | `orchestrator` | Rook | Runs the project: splits work, starts experts in parallel, checks their output, reports to the project lead. |
| 2 | `meta-agent` | Forge | Creates and repairs the team itself: agent files, skill files and knowledge folders. |
| 3 | `nltk-expert` | Vada | Owns everything NLTK: tokenizing, stopwords, VADER sentiment, word frequency and collocations. |
| 4 | `spacy-expert` | Dex | Owns everything spaCy: entities, the EntityRuler, noun chunks, lemmas, the dependency parse and displaCy. |
| 5 | `dataset-curator` | Sift | Prepares the review sample: source, filters, balanced sampling, privacy, citation. |
| 6 | `build-pipeline-engineer` | Crank | Owns the Python build that runs both libraries on Netlify and writes the static JSON. |
| 7 | `pyodide-engineer` | Wasabi | Makes NLTK run live in the visitor's browser for the Analyze-your-own-review box. |
| 8 | `frontend-engineer` | Pixel | Builds the web app: one dashboard page and the Resources page, in plain HTML, CSS and JavaScript. |
| 9 | `data-viz-designer` | Hue | Chooses the chart for each result and makes it readable: colours, labels, ordering. |
| 10 | `netlify-engineer` | Ship | Owns netlify.toml and the deploy: Python version, build command, publish folder, headers. |
| 11 | `qa-engineer` | Glitch | Tests the build and the live site, and reviews other experts' work. |
| 12 | `nlp-evaluator` | Sage | Measures how good the NLP is and reports honestly: VADER against star ratings, entities against a hand-checked sample. |
| 13 | `technical-writer` | Quill | Writes the README, the Resources page text and the reports in plain language. |

## Skills (39)

Each skill is a file in `.claude/skills/<skill>/SKILL.md`. The last column shows which agents share it.

| Skill | What it is for | Shared by |
|---|---|---|
| `read-knowledge-first` | Read your own knowledge folder before answering or writing code. Use at the start of every task. | all 13 agents |
| `tokenize-text` | Split review text into sentences and word tokens with NLTK. Use before counting words or showing tokens. | nltk-expert, pyodide-engineer, nlp-evaluator |
| `remove-stopwords` | Remove filler words before counting. Use for top words and key phrases, never before VADER. | nltk-expert |
| `score-sentiment-vader` | Score the sentiment of a review, sentence or short phrase with NLTK's VADER. | nltk-expert, nlp-evaluator, pyodide-engineer |
| `count-word-frequency` | Count the most common words with NLTK FreqDist. Use for the top-words chart. | nltk-expert, data-viz-designer |
| `find-collocations` | Find two-word key phrases with NLTK's BigramCollocationFinder. | nltk-expert |
| `manage-nltk-data` | Download and package NLTK data for the build server and the browser. | nltk-expert, build-pipeline-engineer, pyodide-engineer |
| `extract-named-entities` | Find people, organizations, places and products with spaCy's NER. | spacy-expert, nlp-evaluator |
| `write-entity-ruler-patterns` | Add custom entity labels such as consoles, brands and game series with spaCy's EntityRuler. | spacy-expert, dataset-curator |
| `extract-noun-chunks` | List what people talk about using spaCy noun chunks. | spacy-expert |
| `parse-aspect-opinions` | Link an opinion adjective to the noun it describes with the dependency parse, then score it. This is the step that needs both libraries. | spacy-expert, nltk-expert, nlp-evaluator |
| `lemmatize-text` | Reduce words to their dictionary form with spaCy so counts are fair. | spacy-expert |
| `render-displacy` | Produce displaCy entity and dependency renders to embed in a static page. | spacy-expert, frontend-engineer |
| `sample-dataset` | Draw a small, balanced, repeatable sample from a large review file. | dataset-curator, nlp-evaluator |
| `protect-privacy` | Keep personal data out of the repository and the site. | dataset-curator, qa-engineer, technical-writer |
| `cite-sources` | End every note, doc and report with the real links it relies on. | dataset-curator, technical-writer, meta-agent, nlp-evaluator |
| `run-build-pipeline` | Run the whole build locally exactly as Netlify will. | build-pipeline-engineer, netlify-engineer, qa-engineer, orchestrator |
| `write-static-json` | Write compact, stable JSON the frontend can read without a server. | build-pipeline-engineer, frontend-engineer |
| `pin-dependencies` | Pin exact versions so every build is the same and nothing unexpected is installed. | build-pipeline-engineer, netlify-engineer |
| `load-pyodide` | Load Python in the browser only when the visitor asks for it. | pyodide-engineer, frontend-engineer |
| `bridge-js-python` | Pass text into Pyodide and get JSON back. | pyodide-engineer |
| `build-accessible-ui` | Make the page usable with a keyboard, a screen reader and a phone. | frontend-engineer, data-viz-designer, qa-engineer |
| `label-library-source` | Show on every result which library produced it: NLTK, spaCy, or both. | frontend-engineer, data-viz-designer, technical-writer, nltk-expert, spacy-expert |
| `escape-untrusted-text` | Treat dataset text and visitor text as data, never as markup or code. | frontend-engineer, qa-engineer, pyodide-engineer |
| `design-charts` | Pick the right chart and make it readable. | data-viz-designer, frontend-engineer |
| `configure-netlify` | Write netlify.toml so the site builds with no settings in the Netlify UI. | netlify-engineer, build-pipeline-engineer |
| `debug-netlify-deploy` | Find and route the cause of a failed deploy. | netlify-engineer, orchestrator |
| `write-pytest-tests` | Write small tests that pin down each library's behaviour and the build output. | qa-engineer, build-pipeline-engineer, nltk-expert, spacy-expert |
| `smoke-test-browser` | Check the built site in a real browser. | qa-engineer, pyodide-engineer, frontend-engineer |
| `evaluate-sentiment` | Measure VADER against the star ratings. | nlp-evaluator, nltk-expert |
| `evaluate-entities` | Measure entity precision on a hand-checked sample. | nlp-evaluator, spacy-expert |
| `report-errors-honestly` | Show what the NLP gets wrong, with numbers and examples. | nlp-evaluator, technical-writer, orchestrator |
| `write-readme` | Write a README a new person can follow to run and deploy the project. | technical-writer |
| `maintain-resources-page` | Keep the Resources page listing every link the project relies on. | technical-writer, frontend-engineer |
| `delegate-in-parallel` | Split a job and start every expert whose inputs are ready at the same time. | orchestrator |
| `peer-review` | Review another expert's work before it is merged. | orchestrator, qa-engineer, nlp-evaluator |
| `create-agent` | Create a new project subagent file in .claude/agents. | meta-agent |
| `create-skill` | Create a new project skill in .claude/skills/<name>/SKILL.md. | meta-agent |
| `audit-team` | Check that agents, skills, knowledge folders and docs all match. | meta-agent, orchestrator |

## Skills per agent

- **orchestrator** (7): read-knowledge-first, run-build-pipeline, debug-netlify-deploy, report-errors-honestly, delegate-in-parallel, peer-review, audit-team
- **meta-agent** (5): read-knowledge-first, cite-sources, create-agent, create-skill, audit-team
- **nltk-expert** (11): read-knowledge-first, tokenize-text, remove-stopwords, score-sentiment-vader, count-word-frequency, find-collocations, manage-nltk-data, parse-aspect-opinions, label-library-source, write-pytest-tests, evaluate-sentiment
- **spacy-expert** (10): read-knowledge-first, extract-named-entities, write-entity-ruler-patterns, extract-noun-chunks, parse-aspect-opinions, lemmatize-text, render-displacy, label-library-source, write-pytest-tests, evaluate-entities
- **dataset-curator** (5): read-knowledge-first, write-entity-ruler-patterns, sample-dataset, protect-privacy, cite-sources
- **build-pipeline-engineer** (7): read-knowledge-first, manage-nltk-data, run-build-pipeline, write-static-json, pin-dependencies, configure-netlify, write-pytest-tests
- **pyodide-engineer** (8): read-knowledge-first, tokenize-text, score-sentiment-vader, manage-nltk-data, load-pyodide, bridge-js-python, escape-untrusted-text, smoke-test-browser
- **frontend-engineer** (10): read-knowledge-first, render-displacy, write-static-json, load-pyodide, build-accessible-ui, label-library-source, escape-untrusted-text, design-charts, smoke-test-browser, maintain-resources-page
- **data-viz-designer** (5): read-knowledge-first, count-word-frequency, build-accessible-ui, label-library-source, design-charts
- **netlify-engineer** (5): read-knowledge-first, run-build-pipeline, pin-dependencies, configure-netlify, debug-netlify-deploy
- **qa-engineer** (8): read-knowledge-first, protect-privacy, run-build-pipeline, build-accessible-ui, escape-untrusted-text, write-pytest-tests, smoke-test-browser, peer-review
- **nlp-evaluator** (11): read-knowledge-first, tokenize-text, score-sentiment-vader, extract-named-entities, parse-aspect-opinions, sample-dataset, cite-sources, evaluate-sentiment, evaluate-entities, report-errors-honestly, peer-review
- **technical-writer** (7): read-knowledge-first, protect-privacy, cite-sources, label-library-source, report-errors-honestly, write-readme, maintain-resources-page
