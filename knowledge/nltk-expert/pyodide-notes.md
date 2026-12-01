# NLTK in the browser with Pyodide

Checked against the Pyodide **stable** docs on 2026-11-30, which were version **314.0.8**
(Pyodide's version numbers jumped from 0.29.x to 314.x; older tutorials show 0.2x URLs).

## NLTK is a built-in Pyodide package

"Packages built in Pyodide" lists `nltk` version **3.9.4** (and `regex`, which NLTK uses).
spaCy is NOT in the list, which is why spaCy runs only at build time in this project.

"Only the Python standard library is available after importing Pyodide." Load NLTK with
`pyodide.loadPackage` (dependencies of official packages are loaded too):

```html
<script src="https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.js"></script>
<script>
  async function main() {
    const pyodide = await loadPyodide();
    await pyodide.loadPackage("nltk");
    // ... put data files in place, then run Python
  }
  main();
</script>
```

`micropip.install("nltk")` also works but needs micropip loaded first; the docs say
`loadPackage` has "less overhead" and suits the case where PyPI resolution is not needed.

NLTK 3.9.4 is after 3.9, so it uses `punkt_tab` (see data-downloads.md).

## The data files are not included

The package is the library only. VADER's lexicon, the stopwords and the Punkt tables must be
placed in Pyodide's virtual file system.

File system facts (file-system page):

- "The default file system used in Pyodide is MEMFS, which is a virtual in-memory file system.
  The data stored in MEMFS will be lost when the page is reloaded."
- JavaScript can read and write it through `pyodide.FS` (Emscripten FS API), for example
  `pyodide.FS.writeFile("/hello.txt", data, { encoding: "utf8" })` and `pyodide.FS.mkdirTree(dir)`.
- A page opened as `file://` cannot fetch data files (Same Origin Policy). "For development
  purposes, you can serve your files with a web server."

## Recommended way: one zip, unpacked on load

Accessing-files page: "you should download external files and save them to the virtual file
system. The recommended way to do this is to zip the files and unpack them into the file
system with `pyodide.unpackArchive()`".

`pyodide.unpackArchive(buffer, format, options)`: `format` is one of 'bztar', 'gztar', 'tar',
'zip', 'wheel'; `options.extractDir` is "The directory to unpack the archive into. Defaults to
the working directory."

Build step (Python, on the build machine): zip the three resources with the nltk_data layout.

```
nltk_data.zip
  sentiment/vader_lexicon.zip                 (leave zipped; VADER reads inside it)
  corpora/stopwords/english
  tokenizers/punkt_tab/english/collocations.tab
  tokenizers/punkt_tab/english/sent_starters.txt
  tokenizers/punkt_tab/english/abbrev_types.txt
  tokenizers/punkt_tab/english/ortho_context.tab
```

Browser:

```javascript
const pyodide = await loadPyodide();
await pyodide.loadPackage("nltk");

const resp = await fetch("/nltk_data.zip");               // same origin, served by Netlify
pyodide.FS.mkdirTree("/nltk_data");
pyodide.unpackArchive(await resp.arrayBuffer(), "zip", { extractDir: "/nltk_data" });

await pyodide.runPythonAsync(`
import nltk
nltk.data.path.insert(0, "/nltk_data")
from nltk.sentiment.vader import SentimentIntensityAnalyzer
sia = SentimentIntensityAnalyzer()
`);
```

Python-side alternative from the same page:

```python
from pyodide.http import pyfetch
response = await pyfetch("/nltk_data.zip")
await response.unpack_archive()          # extracts into the working directory by default
```

## Calling it from the page

```javascript
pyodide.globals.set("user_text", textarea.value);          // avoids string-escaping bugs
const json = pyodide.runPython(`
import json
json.dumps(sia.polarity_scores(user_text))
`);
const scores = JSON.parse(json);
```

`pyodide.globals` is "an alias to the global Python namespace". Returning a JSON string keeps
the JS side simple.

## Practical notes (observations, not from the docs)

- Serve `nltk_data.zip` from the same site. Loading from another host needs CORS headers; the
  docs make the same point for wheels fetched from custom URLs.
- Whether `nltk.download()` works inside the browser was not verified. Do not depend on it;
  ship the files.
- If only VADER is needed live, ship only `sentiment/vader_lexicon.zip` and tokenize with
  `RegexpTokenizer` or `TweetTokenizer`, which need no data (see tokenizers.md). VADER itself
  needs no tokenizer data.
- First load downloads the Pyodide runtime plus NLTK and its dependencies. Show a "loading
  Python" state and run the analysis only after the promise resolves.
- Pin the Pyodide version in the script URL so the page does not change under you.
- Use the same NLTK data at build time and in the browser so static and live scores agree.
  The NLTK versions can still differ (pip on the build machine against 3.9.4 in Pyodide);
  record both on the method page.

## Sources

- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- https://pyodide.org/en/stable/usage/loading-packages.html
- https://pyodide.org/en/stable/usage/file-system.html
- https://pyodide.org/en/stable/usage/accessing-files.html
- https://pyodide.org/en/stable/usage/faq.html
- https://pyodide.org/en/stable/usage/api/js-api.html
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/sentiment/vader.py
