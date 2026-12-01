# NLTK data downloads

NLTK the library (pip) does not include corpora, lexicons or tokenizer models. They are
separate "data packages" fetched with the downloader.

## Exact resource names for PixelPulse

| Used by | Download id | Where it lands inside nltk_data | Verified from |
| --- | --- | --- | --- |
| `sent_tokenize`, `word_tokenize` | `punkt_tab` | `tokenizers/punkt_tab/english/` (collocations.tab, sent_starters.txt, abbrev_types.txt, ortho_context.tab) | punkt.py source |
| `stopwords.words('english')` | `stopwords` | `corpora/stopwords/` (file `english`) | corpus/__init__.py source |
| `SentimentIntensityAnalyzer()` | `vader_lexicon` | `sentiment/vader_lexicon.zip` (read from inside the zip: `vader_lexicon/vader_lexicon.txt`) | vader.py source |

`punkt` (the old pickled model) is NOT what current NLTK loads. Since NLTK 3.9 (August 2024,
"Avoid need for pickled models, resolves security vulnerability CVE-2024-39705") the tokenizer
looks for `punkt_tab`. Downloading only `punkt` gives a `LookupError`.

## Downloading

```python
import nltk
for pkg in ("punkt_tab", "stopwords", "vader_lexicon"):
    nltk.download(pkg, quiet=True)
```

Signature (nltk.downloader API):

```python
download(info_or_id=None, download_dir=None, quiet=False, force=False,
         prefix='[nltk_data] ', halt_on_error=True, raise_on_error=False, print_error_to=...)
```

- No arguments: opens the interactive downloader (GUI if Tkinter is available). Never call it
  that way in a build script.
- `download_dir`: "may be used to specify a different installation target".
- `quiet=True`: no progress output in build logs.
- `raise_on_error=True`: make a failed download stop the build instead of failing later.

Command line form:

```bash
python -m nltk.downloader [-d DATADIR] [-q] [-f] [-k] PACKAGE_IDS
python -m nltk.downloader -d ./nltk_data punkt_tab stopwords vader_lexicon
```

## Where NLTK looks: nltk.data.path and NLTK_DATA

- `nltk.data.path`: "A list of directories where the NLTK data package might reside. These
  directories will be checked in order when looking for a resource".
- Default download target (downloader docs): a system-wide directory if writable, otherwise
  the user's home. On non-Windows platforms the first of these that exists or can be created:
  `/usr/share/nltk_data`, `/usr/local/share/nltk_data`, `/usr/lib/nltk_data`,
  `/usr/local/lib/nltk_data`, `~/nltk_data`. Recommended Windows location: `C:\nltk_data`.
- If the data is somewhere else: "you will need to set the `NLTK_DATA` environment variable to
  specify the location of the data", or with `-d`: "be sure to set the `NLTK_DATA` environment
  variable accordingly".
- A resource that cannot be found raises `LookupError` with a message pointing at the downloader.

## Pattern for a build server (observation)

Keep the data inside the project so the build does not depend on a home directory:

```python
import os, nltk

DATA_DIR = os.path.join(os.path.dirname(__file__), "nltk_data")
os.makedirs(DATA_DIR, exist_ok=True)
if DATA_DIR not in nltk.data.path:
    nltk.data.path.insert(0, DATA_DIR)          # search here first

for pkg, probe in (("punkt_tab", "tokenizers/punkt_tab/english/"),
                   ("stopwords", "corpora/stopwords"),
                   ("vader_lexicon", "sentiment/vader_lexicon.zip")):
    try:
        nltk.data.find(probe)                   # skip the network if already present
    except LookupError:
        nltk.download(pkg, download_dir=DATA_DIR, quiet=True, raise_on_error=True)
```

- Add to `nltk.data.path` (or set `NLTK_DATA`) BEFORE the first tokenizer or VADER call.
- The same `nltk_data` folder can be zipped and shipped to the browser for Pyodide
  (see pyodide-notes.md), so the build and the browser use identical data.
- Setting it by environment variable instead: `NLTK_DATA=./nltk_data python build.py`.

## Manual installation (data.html)

Create the `nltk_data` folder with subfolders (`corpora`, `sentiment`, `tokenizers`, ...),
download a package zip and unzip it into the matching subfolder. The docs give this URL shape:
`https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/brown.zip`
is unzipped to `nltk_data/corpora/brown`. By the same pattern the three packages above would be
`packages/tokenizers/punkt_tab.zip`, `packages/corpora/stopwords.zip`,
`packages/sentiment/vader_lexicon.zip` (pattern inferred, exact URLs unverified).
The package index is listed at https://www.nltk.org/nltk_data/ (could not be opened by the
scraper on 2026-11-30).

## Sources

- https://www.nltk.org/data.html
- https://www.nltk.org/api/nltk.downloader.html
- https://www.nltk.org/api/nltk.data.html
- https://www.nltk.org/news.html
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/tokenize/punkt.py
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/sentiment/vader.py
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/corpus/__init__.py
