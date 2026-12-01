# requirements.txt and pinning

Notes from the official pip documentation (v26.3) and the spaCy models page, read 2026-11-30.

## What a requirements file can contain

Line types listed in the pip "Requirements File Format" page:

```
[[--option]...]
<requirement specifier>
<archive url/path>
[-e] <local project path>
[-e] <vcs project url>
```

Plus `-r other-requirements.txt` (include another file) and `-c constraints.txt` (constraints).

Rules (quoted):

- Comments: "A line that begins with `#` is treated as a comment and ignored. Whitespace followed by a `#` causes the `#` and the remainder of the line to be treated as a comment."
- Continuation: "A line ending in an unescaped `\` is treated as a line continuation and the newline following it is effectively ignored."
- "Comments are stripped *after* line continuations are processed."
- Encoding: "The default encoding for requirement files is `UTF-8`".
- Environment variables can be used in the POSIX form `${VAR}`.

Example block from the pip docs:

```
# It is possible to specify requirements as plain names.
pytest
pytest-cov
beautifulsoup4

# The syntax supported here is the same as that of requirement specifiers.
docopt == 0.6.1
requests [security] >= 2.8.1, == 2.8.* ; python_version < "2.7"
urllib3 @ https://github.com/urllib3/urllib3/archive/refs/tags/1.26.8.zip

# It is possible to refer to other requirement files or constraints files.
-r other-requirements.txt
-c constraints.txt

# It is possible to refer to specific local distribution paths.
./downloads/numpy-1.9.2-cp34-none-win32.whl

# It is possible to refer to URLs.
http://wxpython.org/Phoenix/snapshot-builds/wxPython_Phoenix-3.0.3.dev1820+49a8884-cp34-none-win_amd64.whl
```

## Requirement specifiers

Examples from the pip "Requirement Specifiers" page:

```
SomeProject
SomeProject == 1.3
SomeProject >= 1.2, < 2.0
SomeProject[foo, bar]
SomeProject ~= 1.4.2
SomeProject == 5.4 ; python_version < '3.8'
SomeProject ; sys_platform == 'win32'
```

Direct URL form (`name @ url`):

```
pip @ https://github.com/pypa/pip/archive/22.0.2.zip
```

Quoting rule: "Use quotes around specifiers in the shell when using `>`, `<`, or when using environment markers." But: "Do *not* use quotes in requirement files."

## Pinning

From the pip "Repeatable Installs" page:

- "Pinning refers to using the `==` operator to require the package to be a specific version."
- "A requirements file, containing pinned package versions can be generated using `pip freeze`. This would pin not only the top-level packages, but also all of their transitive dependencies."

So pinning only `nltk` and `spacy` is not enough for a repeatable build. Their dependencies can still change. Two acceptable approaches:

1. `pip freeze > requirements.txt` from a clean virtual environment that has only the project packages. Everything is pinned.
2. A short hand-written file with `==` pins for the top-level packages. Simpler to read, less repeatable.

For a graded project that must build on Netlify weeks later, use approach 1, or approach 2 plus a note in the README.

## Hash checking (optional)

"Beyond pinning version numbers, you can add hashes against which to verify downloaded packages":

```
FooProject == 1.2 --hash=sha256:2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
```

"This protects against a compromise of PyPI or the HTTPS certificate chain." `--hash` is a per-requirement option, and `--require-hashes` turns the mode on for the whole file. This is more than the project needs. Know that it exists.

## The spaCy model wheel by direct URL

spaCy models are not normal PyPI packages. They are release files on GitHub. The spaCy docs show this `requirements.txt` form:

```
spacy>=3.0.0,<4.0.0
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl
```

And the same thing on the command line:

```
pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.0.0/en_core_web_sm-3.0.0-py3-none-any.whl
```

Rules:

- "All pipeline packages are versioned and specify their spaCy dependency." The model version must match the installed spaCy minor version (model `3.7.x` goes with spaCy `3.7.x`). The version numbers above are the examples on the docs page. Use the pair that matches the spaCy version we pin.
- With the model in `requirements.txt`, Netlify installs it in the same `pip install` step. The build does not need `python -m spacy download`.
- Load it with `spacy.load("en_core_web_sm")` or `import en_core_web_sm; nlp = en_core_web_sm.load()`.

## Example file for PixelPulse (project example)

```
# NLP libraries (keep nltk on the same line as the Pyodide copy, 3.9.x)
nltk==3.9.4
spacy==<pinned version>
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-<version>/en_core_web_sm-<version>-py3-none-any.whl

# Tests (can live in requirements-dev.txt instead)
pytest==<pinned version>
```

Fill the placeholders from the working local environment with `pip freeze`. Do not guess version numbers.

Keep test-only and browser-test packages (`pytest`, `pytest-playwright`) in a separate `requirements-dev.txt` that starts with `-r requirements.txt`. Netlify installs only `requirements.txt`, so the deploy stays fast.

## Sources

- https://pip.pypa.io/en/stable/reference/requirements-file-format/
- https://pip.pypa.io/en/stable/reference/requirement-specifiers/
- https://pip.pypa.io/en/stable/topics/repeatable-installs/
- https://spacy.io/usage/models
- https://docs.netlify.com/build/configure-builds/manage-dependencies/
