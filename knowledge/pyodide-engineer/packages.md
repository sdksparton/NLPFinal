# Packages in Pyodide

Notes from the official Pyodide docs, stable (314.0.8), read 2026-11-30.

## The starting point

"Only the Python standard library is available after importing Pyodide." Everything else has to be loaded.

There are two loaders:

- `pyodide.loadPackage()` (JavaScript) - loads packages from the Pyodide distribution, or a wheel by URL.
- `micropip.install()` (Python) - "for pure Python packages with wheels as well as Pyodide packages (including Emscripten/wasm32 binary wheels)."

## pyodide.loadPackage

Signature: `pyodide.loadPackage(names, options)`. "Load packages from the Pyodide distribution or Python wheels by URL."

```js
await pyodide.loadPackage("numpy");
await pyodide.loadPackage(["cycler", "pytz"]);
await pyodide.loadPackage(
  "https://foo/bar/numpy-1.22.3-cp310-cp310-emscripten_3_1_13_wasm32.whl",
);
```

You can also ask for packages while Pyodide starts: `loadPyodide({ packages: ["nltk"] })`. The `packages` option is "A list of packages to load as Pyodide is initializing."

`pyodide.loadPackagesFromImports(code, options)`: "Inspect a Python code chunk and use pyodide.loadPackage() to install any known packages that the code chunk imports."

## micropip

```js
await pyodide.loadPackage("micropip");
const micropip = pyodide.pyimport("micropip");
await micropip.install('snowballstemmer');
pyodide.runPython(`
  import snowballstemmer
  stemmer = snowballstemmer.stemmer('english')
  print(stemmer.stemWords('go goes going gone'.split()))
`);
```

A wheel URL works too:

```python
import micropip
micropip.install(
    'https://example.com/files/snowballstemmer-2.0.0-py2.py3-none-any.whl'
)
```

What micropip can install (quoted):

- "pure Python wheels from PyPI with micropip."
- "pure Python and binary wasm32/emscripten wheels (also informally known as 'Pyodide packages' or 'packages built by Pyodide') from the JsDelivr CDN and custom URLs."

## nltk is in the package list

Checked on the "Packages built in Pyodide" page for 314.0.8:

| Package | Version in Pyodide 314.0.8 |
| --- | --- |
| nltk | 3.9.4 |
| regex | 2026.3.32 |
| joblib | 1.5.3 |
| click | 8.3.1 |
| tqdm | 4.67.3 |
| micropip | 0.11.1 |
| numpy | 2.4.6 |
| scikit-learn | 1.8.0 |
| pandas | 3.0.2 |

So for PixelPulse the load line is:

```js
await pyodide.loadPackage("nltk");
```

`regex` is the compiled dependency of nltk, and it is in the list, which is why nltk works. The file `pyodide-lock.json` is the "Lockfile for Python packages, used by pyodide.loadPackage and micropip.install."

Pin the build-time NLTK in `requirements.txt` to the same 3.9.x line as the browser copy, so the two give the same numbers.

## spaCy is not in the package list

Checked on the same page: `spacy`, `thinc`, `cymem`, `preshed`, `murmurhash`, `srsly`, and `blis` are all "not listed".

Why this matters:

- spaCy and those dependencies are compiled extension packages (C / Cython). A browser cannot run a normal Linux, Windows, or macOS wheel.
- Per the docs, micropip installs only pure Python wheels, or "binary wasm32/emscripten wheels". A compiled package needs a wasm32/emscripten wheel built for this exact Pyodide version.
- No such build is in the 314.0.8 distribution, so `loadPackage("spacy")` and `micropip.install("spacy")` are not an option for this project.

Project decision that follows: spaCy runs only in Python at Netlify build time and writes static JSON. The browser runs only NLTK.

## NLTK data (project note, not from the Pyodide docs)

The Pyodide `nltk` package is the library only. Corpora such as `vader_lexicon` or `punkt_tab` are separate data files. In the browser, fetch them from our own site and write them into the virtual file system (see `filesystem.md`), then point NLTK at the folder with `nltk.data.path.append("/nltk_data")`. Unverified against Pyodide docs: whether `nltk.download()` works in the browser. Do not rely on it.

## Sources

- https://pyodide.org/en/stable/usage/loading-packages.html
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- https://pyodide.org/en/stable/usage/api/js-api.html
- https://pyodide.org/en/stable/usage/downloading-and-deploying.html
