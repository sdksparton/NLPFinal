# Build pipeline design

Design notes for the PixelPulse build script. The Python facts are from the official Python docs (3.15.2 docs, read 2026-11-30). The design rules are project guidance and are marked as such.

## Goal

One command reads about 300 video game reviews, runs NLTK and spaCy, and writes static JSON into the publish folder. Netlify runs that command on every push. A developer runs the same command locally.

## Rule 1: a single entry point (project guidance)

- One script, for example `build.py`, is the only thing `netlify.toml` calls: `command = "python build.py"`.
- The script calls the steps in order: load data, validate, NLTK analysis, spaCy analysis, aggregate, write JSON, copy static files.
- Each step is a function in a module that can be imported and tested alone.

```python
def main(argv=None) -> int:
    args = parse_args(argv)
    reviews = load_reviews(args.input)
    validate(reviews)
    results = analyze(reviews)
    write_outputs(results, args.out)
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

## Rule 2: fail the build with a non-zero exit code

From the `sys.exit` docs:

- "Raise a `SystemExit` exception, signaling an intention to exit the interpreter."
- "If it is an integer, zero is considered 'successful termination' and any nonzero value is considered 'abnormal termination' by shells and the like."
- "Most systems require it to be in the range 0-127, and produce undefined results otherwise."
- "Unix programs generally use 2 for command line syntax errors and 1 for all other kinds of errors."
- "If another type of object is passed, `None` is equivalent to passing zero, and any other object is printed to `stderr` and results in an exit code of 1. In particular, `sys.exit("some error message")` is a quick way to exit a program when an error occurs."
- "Cleanup actions specified by finally clauses of try statements are honored".

How to use this:

- An uncaught exception already ends Python with a non-zero code. Do not wrap the whole pipeline in `try: ... except Exception: pass`. That hides the failure and deploys a broken site.
- For expected problems, stop with a clear message: `sys.exit("ERROR: data/reviews.csv has 0 rows")`. That prints to stderr and exits with code 1.
- Never write a partial or empty JSON file and exit 0.

Netlify runs the build command in Bash. A command that exits non-zero fails the build, and the previous deploy stays live. That is the safety net.

Checks that should fail the build:

1. Input file missing or empty.
2. Review count below a minimum (for example fewer than 250 when about 300 are expected).
3. A required field is missing in any review.
4. A model or NLTK resource failed to load.
5. A score is `NaN` (use `allow_nan=False`, see `json-output.md`).
6. An output file is missing or empty after writing.

## Rule 3: idempotent steps (project guidance)

Running the build twice must give the same result as running it once.

- Create folders with `Path.mkdir(parents=True, exist_ok=True)`. The docs: with `exist_ok` true, "`FileExistsError` will not be raised unless the given path already exists in the file system and is not a directory (same behavior as the POSIX `mkdir -p` command)."
- Overwrite output files completely. Never append.
- Build only inside the output folder. Never modify the input data.
- Remove old generated files first if file names can change between runs, so no stale file is published.
- No dependence on the current working directory. Build paths from `Path(__file__).resolve().parent`. (`resolve()`: "Make the path absolute, resolving any symlinks.")
- No dependence on a warm cache. The build must pass on an empty Netlify cache.

## argparse for the entry point

Minimal pattern from the argparse docs:

```python
parser = argparse.ArgumentParser(
                    prog='ProgramName',
                    description='What the program does',
                    epilog='Text at the bottom of help')
parser.add_argument('filename')           # positional argument
parser.add_argument('-c', '--count')      # option that takes a value
parser.add_argument('-v', '--verbose',
                    action='store_true')  # on/off flag
args = parser.parse_args()
```

Argument options (quoted):

- `type` - "The type to which the command-line argument should be converted."
- `default` - "The value produced if the argument is absent from the command line and if it is absent from the namespace object."
- `choices` - "A sequence of the allowable values for the argument."
- `required` - "Whether or not the command-line option may be omitted (optionals only)."
- `'store_true'` stores `True` when the flag is given, with a default of `False`.

Errors: with a bad argument list, `parse_args()` "will print a *message* to `sys.stderr` and exit with a status code of 2." `ArgumentParser.error(message)` does the same.

For PixelPulse:

```python
def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Build PixelPulse data files")
    p.add_argument("--input", type=Path, default=ROOT / "data" / "reviews.csv")
    p.add_argument("--out", type=Path, default=ROOT / "site" / "data")
    p.add_argument("--limit", type=int, default=None, help="only first N reviews (local testing)")
    p.add_argument("--skip-spacy", action="store_true", help="faster local runs")
    return p.parse_args(argv)
```

- Every argument has a default, so `python build.py` with no arguments is the real build. Netlify uses that form.
- Passing `argv` into `main` and `parse_args` lets tests call `main(["--limit", "5", "--out", str(tmp_path)])` without a subprocess.

## Logging

- Print one line per step with counts: `loaded 300 reviews`, `wrote site/data/summary.json (12 KB)`. These lines appear in the Netlify deploy log.
- Print errors to `sys.stderr`.
- Load heavy objects once (the spaCy pipeline, the VADER analyzer), not once per review.

## Contract with the other agents (project guidance)

- The frontend and the data-viz designer depend on the JSON shape. Write the shape down (file names, keys, types) and change it only with their agreement.
- The pyodide-engineer needs the NLTK data zip in the publish folder and the same NLTK version line as the browser.
- The qa-engineer tests `main()` and the output files.

## Sources

- https://docs.python.org/3/library/sys.html
- https://docs.python.org/3/library/argparse.html
- https://docs.python.org/3/library/pathlib.html
- https://docs.python.org/3/library/json.html
- https://docs.netlify.com/build/configure-builds/overview/
