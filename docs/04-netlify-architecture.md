# 04 - Netlify: what it can and cannot run

Netlify can run Python **while building** the site but not **while serving** it. So Python
runs either at build time (Netlify's build machine) or in the visitor's browser (Pyodide).

## 1. Python at build time

The build image is "based on Ubuntu version 24.04 (also called Noble Numbat)". The docs give
the default Python as `3.x` (no exact number) and the available versions as "Any official
Python version". pip "corresponds with the installed Python version".

Ways to choose the version, from the dependency docs:

- Set a `PYTHON_VERSION` environment variable.
- Add `runtime.txt` to the base directory: "the version number only: `x.y`, with no trailing newline".
- Use a `Pipfile` (Pipenv).

**`.python-version` is not listed** in the Netlify docs for Python (only the Node, Ruby, Go and
Swift equivalents are). It was not tested. Use `PYTHON_VERSION`.

There is no fixed list of supported versions. Because the default is only "3.x", pin it.
Python 3.13 is used because it is the version the build was tested on locally: spaCy 3.8.18 supports 3.10 to 3.15 and NLTK needs 3.10 or later.
Example `netlify.toml` (its config page was not opened; the variable can also be set in the UI):

```toml
[build]
  command = "python pipeline/build.py"
  publish = "site"

[build.environment]
  PYTHON_VERSION = "3.13"
```

### Dependencies are installed automatically

A `requirements.txt` in the base directory is the file "Netlify will use to install your
dependencies by running `pip install`", before the build command runs.

```text
# requirements.txt
nltk==3.9.4
spacy==3.8.18
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```

`nltk` is pinned to 3.9.4 because that is the version inside Pyodide 314.0.8, so build and
browser give the same scores (PyPI's latest is 3.10.4). NLTK data is not a pip package: the
build script must call `nltk.download` for `punkt_tab`, `stopwords` and `vader_lexicon`.

## 2. Dependency caching

- "After the initial build, we'll cache the dependencies" so later builds are faster.
- Cached folders are listed under `$NETLIFY_CACHE_DIR` in the image's `run-build-functions.sh`.
  That file was not opened, so assume `nltk_data` is not cached and download it each build.

## 3. Build time limit

- Not in the docs pages read. A Netlify support engineer wrote on the support forum (April 2024)
  that the default is 15 minutes. Treat that as the limit, possibly out of date.
  PixelPulse should need a minute or two (an estimate, not a measurement).

## 4. Netlify Functions: no Python

The functions docs offer three language choices: **TypeScript, JavaScript, Go**. Python does not
appear on the functions pages read (the docs never say "not supported"; it is simply absent).
So spaCy and NLTK cannot run per request on Netlify. PixelPulse uses no functions.

## 5. Python in the browser with Pyodide

Pyodide is CPython compiled to WebAssembly. Current stable: **314.0.8** (Python 3.14.2).

```html
<script src="https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.js"></script>
```

Only the standard library is available at first. Other packages are loaded with
`pyodide.loadPackage()` (packages built into the Pyodide distribution) or `micropip`.

- `nltk`: **yes**, version 3.9.4. Pure Python wheel; its only dependency is `regex`, also included.
- `spacy`: **no**. Not in the package list or the lock file.

Why spaCy is missing: it needs compiled extensions, and each needs a WebAssembly build. The
request to add it (pyodide-recipes issue #179, opened July 2020) is still open; a comment notes
`cython-blis` only builds with a generic setting because SSE is "not fully supported for WASM
yet". `micropip` installs only pure Python or Pyodide-built wheels, so it cannot fetch spaCy.

Caveat: a community demo, spacy-wasm (spaCy Universe), does run spaCy in the browser with
its own builds. Possible, but unofficial and heavy. PixelPulse does not do this.

### Loading NLTK and its data

```js
const pyodide = await loadPyodide();
await pyodide.loadPackage("nltk");              // also loads regex

const zip = await (await fetch("/nltk_data.zip")).arrayBuffer();
pyodide.unpackArchive(zip, "zip", { extractDir: "/nltk_data" });

pyodide.runPython(`
import nltk
nltk.data.path.append("/nltk_data")
from nltk.sentiment.vader import SentimentIntensityAnalyzer
sia = SentimentIntensityAnalyzer()
`);
```

- `fetch` + `unpackArchive` is the documented method. `extractDir` was not on the page read; check the JS API.
- Build `nltk_data.zip` during the Netlify build and publish it with the site (same origin, no
  CORS problem). Include only `tokenizers/punkt_tab/english/`, `corpora/stopwords/english` and
  `sentiment/vader_lexicon.zip`. The full `punkt_tab.zip` is 4.3 MB: it holds every language.
- Not verified: whether `nltk.download()` works inside Pyodide, and the first-load size and
  time. Load Pyodide only when the visitor opens the analyze box and show a loading state.
- Pyodide cannot be opened from `file://`. Test with a local web server.

## 6. Recommended architecture

```mermaid
flowchart TD
    A[Laptop, one time: sample 300 reviews, drop user IDs] --> B[data/reviews_sample.json in git]
    B --> C[Netlify build: Python 3.13]
    C --> E[pip install requirements.txt, then pipeline/build.py]
    E --> F[NLTK: tokens, top words, collocations, VADER]
    E --> G[spaCy: entities, noun chunks, aspect opinions, displaCy HTML]
    F --> H[site/data/*.json + nltk_data.zip]
    G --> H
    H --> I[Netlify CDN: static files only]
    I --> J[Browser: dashboard reads JSON]
    I --> K[Browser: Pyodide + NLTK for Analyze your own review]
```

## Sources

- https://docs.netlify.com/build/configure-builds/available-software-at-build-time/
- https://docs.netlify.com/build/configure-builds/manage-dependencies/
- https://docs.netlify.com/build/configure-builds/troubleshooting-tips/
- https://docs.netlify.com/build/functions/overview/
- https://docs.netlify.com/build/functions/get-started/
- https://docs.netlify.com/build/functions/lambda-compatibility/
- https://answers.netlify.com/t/extending-build-time/116675
- https://pyodide.org/en/stable/usage/quickstart.html
- https://pyodide.org/en/stable/usage/loading-packages.html
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- https://pyodide.org/en/stable/usage/accessing-files.html
- https://pyodide.org/en/stable/usage/faq.html
- https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide-lock.json
- https://raw.githubusercontent.com/pyodide/pyodide-recipes/main/packages/nltk/meta.yaml
- https://github.com/pyodide/pyodide-recipes/issues/179
- https://spacy.io/universe/project/spacy-wasm
- https://pypi.org/project/spacy/
- https://pypi.org/project/nltk/
