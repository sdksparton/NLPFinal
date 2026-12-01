# pyodide-engineer knowledge folder

Reference notes taken from the official Pyodide documentation (pyodide.org, stable = version 314.0.8, read 2026-11-30).

- `loading-pyodide.md` - current stable version, CDN script URL, `loadPyodide()` and its options (`indexURL` and others).
- `packages.md` - `loadPackage`, `micropip`, the built-in package list (nltk is in it, spaCy is not) and why.
- `filesystem.md` - the Emscripten virtual file system, `pyodide.FS`, fetching files into it, `unpackArchive`.
- `js-python-bridge.md` - `runPython` / `runPythonAsync`, `pyodide.globals`, `toJs` / `to_py`, strings in and JSON out.
- `performance.md` - download size, lazy loading on click, web workers, caching.
