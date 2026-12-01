# PixelPulse research docs

Research notes for PixelPulse, a Video Game Review Analyzer built for an NLP final project.
Every fact in these docs was checked against the pages listed in each file's "Sources" section
on 2026-11-30. Where something could not be verified, the doc says so.

## Summary (use case and architecture decision)

1. PixelPulse reads video game reviews and shows what people feel and what they talk about.
2. It shows sentiment, top words, key phrases, named things (people, places, brands, consoles, games) and aspect opinions such as "battery life" -> "terrible".
3. It uses two libraries on purpose: NLTK for counting, phrases and lexicon sentiment; spaCy for entities, grammar and aspect-opinion pairs.
4. The data is a ~300 review sample from the Video_Games category of Amazon Reviews 2023 (McAuley Lab, UCSD).
5. The site is one static web app on Netlify. No server, no functions, no database.
6. At Netlify build time, Python runs NLTK and spaCy over the sample and writes static JSON files.
7. In the browser, NLTK runs live through Pyodide for the "Analyze your own review" box.
8. spaCy does not run in the browser: it is not in the Pyodide package list, so its panels use the build-time JSON only.
9. Netlify Functions are not used: the docs only show TypeScript, JavaScript and Go for functions, not Python.
10. The review sample is committed to the repo, so the build never downloads the full dataset.

## Index

| File | What it covers |
| --- | --- |
| [01-nltk-strengths.md](01-nltk-strengths.md) | Tokenizing, stopwords, VADER sentiment and thresholds, FreqDist, bigram collocations, VADER's limits |
| [02-spacy-strengths.md](02-spacy-strengths.md) | `en_core_web_sm` pipeline, entity labels, noun chunks, lemmas, dependency rules for aspect opinions, EntityRuler, displaCy, small-model errors |
| [03-dataset.md](03-dataset.md) | Amazon Reviews 2023, fields, sampling plan, privacy, citation, licence wording as actually stated |
| [04-netlify-architecture.md](04-netlify-architecture.md) | What Netlify can and cannot run, Python at build time, Pyodide in the browser, caching, limits, final diagram |
| [05-why-both-libraries.md](05-why-both-libraries.md) | One-page NLTK vs spaCy comparison and which app panel each one powers |

## Versions seen on 2026-11-30

| Thing | Version | Where seen |
| --- | --- | --- |
| Pyodide (stable) | 314.0.8, Python 3.14.2 | pyodide.org quickstart, `pyodide-lock.json` |
| NLTK inside Pyodide | 3.9.4 | Pyodide package list and lock file |
| NLTK on PyPI | 3.10.4 | pypi.org/project/nltk |
| spaCy on PyPI | 3.8.18 (Python >=3.10, <3.16) | pypi.org/project/spacy |
| `en_core_web_sm` | 3.8.0, 12 MB | spacy.io/models/en |
| Netlify build image | Ubuntu 24.04 (Noble), Python default `3.x` | docs.netlify.com |

## Points that differ from the first plan

These are covered in detail in the files above. Short list:

- Netlify's docs list `PYTHON_VERSION`, `runtime.txt` and `Pipfile` for choosing Python. They do not list `.python-version`. Do not rely on it.
- The docs do not give a fixed list of Python versions. They say default `3.x` and "Any official Python version".
- NLTK in the browser is 3.9.4 but PyPI is on 3.10.4. Pin `nltk==3.9.4` in `requirements.txt` so build and browser match.
- The Hugging Face loading example needs `trust_remote_code=True`. Current `datasets` (4.0.0 and later) dropped script loading. Download the `.jsonl.gz` file directly instead.
- The dataset states no licence. See 03-dataset.md before publishing review text.
- "spaCy cannot run in the browser" is too strong. It is not in the official Pyodide distribution; one community demo (spacy-wasm) does run it with custom builds. For this project it stays build-time only.

## Sources

- https://pyodide.org/en/stable/usage/quickstart.html
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide-lock.json
- https://pypi.org/project/nltk/
- https://pypi.org/project/spacy/
- https://spacy.io/models/en
- https://docs.netlify.com/build/configure-builds/available-software-at-build-time/
- https://docs.netlify.com/build/configure-builds/manage-dependencies/
- https://amazon-reviews-2023.github.io/

## Team docs

- [expert-roster.md](expert-roster.md): the 13 agents, their jobs and the 39 skills they share
- [agent-brains.md](agent-brains.md): each agent's name, model and personality
- [../reports/evaluation.md](../reports/evaluation.md): measured accuracy of both libraries on this data
