# Python at Netlify build time

Notes from the official Netlify docs, read 2026-11-30.

## Where this is documented

Two pages:

1. "Manage build dependencies", section "Python" - how to choose the version and how dependencies are installed.
2. "Available software at build time" - the table of languages on the build image.

## The build image

The current build image is "Ubuntu version 24.04 (also called Noble Numbat)". To check which image a project uses: **Project configuration > Developer settings > Continuous deployment > Build image selection**. The deploy log also lists the software versions the build used.

## Supported Python versions

The Python row of the languages table, as written on the page:

| Language | Default version | Available versions | Set the version using |
| --- | --- | --- | --- |
| Python | `3.x` | "Any official Python version" | "Build environment variable `PYTHON_VERSION`, `Pipfile` file, or `runtime.txt` file" |

- The docs give the default only as `3.x`. They do not name an exact number. The manage-dependencies page says: "The default Python version is determined by the site's selected build image."
- Because the default is not a fixed number, always pin the version yourself.
- `pip`: "Corresponds with the installed Python version."
- `Pipenv`: "Corresponds with the installed Python version. Defaults to `latest`".

## How to pin the version

Quoted from "Manage build dependencies":

"You can choose the Python version we use to build your site in one of the following ways:

- Set a `PYTHON_VERSION` environment variable.
- Add a `runtime.txt` file to the site's base directory in your repository. The file must include the version number *only*: `x.y`, with no trailing newline.
- Use Pipenv to specify a version and save it to a `Pipfile` in the site's base directory in your repository."

Notes:

- `.python-version` is not listed on either page. Do not rely on it. (Unverified: it may work on the current image, but the docs do not say so.)
- `runtime.txt` is strict: version number only, no trailing newline. Many editors add a newline, so `PYTHON_VERSION` is the safer choice.

Recommended for PixelPulse, in `netlify.toml`:

```toml
[build.environment]
  PYTHON_VERSION = "3.13"
```

Project guidance on the number: pick a version for which spaCy and its model publish ready-made wheels, and use the same version in the local `.venv`. If pip has to compile spaCy from source on Netlify, the build is slow and can fail. The exact number is our choice, not a Netlify rule. Check the deploy log to confirm the version that ran.

## Automatic install of requirements.txt

Quoted: "If your build requires any Python dependencies, you must provide a list of these for installation using pip or Pipenv."

With pip:

```
pip freeze > requirements.txt
```

"This creates a `requirements.txt` file that Netlify will use to install your dependencies by running `pip install`."

- The file goes in the site's base directory (the repo root, unless `base` is set).
- Netlify runs the install before the build command. The build command does not need its own `pip install -r requirements.txt` line.
- The docs point to the pip "requirements file format" page for the syntax, so direct wheel URLs work the same as with local pip (see the build-pipeline-engineer notes for the spaCy model line).

With Pipenv: commit `Pipfile` to the base directory. "Netlify will run `pipenv install` to install your dependencies." Commit `Pipfile.lock` too for exact versions. Do not have both a `Pipfile` and a `requirements.txt`. PixelPulse uses `requirements.txt`.

## NLTK data at build time (project note)

`pip install nltk` installs the library, not the corpora. The build script must get the data itself, for example:

```python
import nltk
nltk.download("vader_lexicon", download_dir="build_cache/nltk_data", quiet=True)
nltk.data.path.append("build_cache/nltk_data")
```

The `nltk.download` call is NLTK behavior, not Netlify behavior. Ask the nltk-expert for the list of resources. A network download during the build can fail, so check the return value and exit non-zero on failure.

## Dependency cache

After the first build, installed dependencies are cached. See `dependency-cache.md`.

## Checklist

1. `requirements.txt` at the repo root, with pinned versions.
2. `PYTHON_VERSION` set in `[build.environment]`.
3. Same Python version in the local virtual environment.
4. First deploy log read from top to bottom: Python version line, `pip install` output, build command output.

## Sources

- https://docs.netlify.com/build/configure-builds/manage-dependencies/
- https://docs.netlify.com/build/configure-builds/available-software-at-build-time/
- https://docs.netlify.com/build/configure-builds/file-based-configuration/
