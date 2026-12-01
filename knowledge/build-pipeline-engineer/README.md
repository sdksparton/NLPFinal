# build-pipeline-engineer knowledge folder

Reference notes taken from the official Python docs (docs.python.org, 3.15.2 at the time of reading), the pip docs (pip v26.3), and the spaCy models page. Read 2026-11-30.

- `requirements-pinning.md` - `requirements.txt` syntax, pinning with `==`, hashes, and installing the spaCy model wheel by direct URL.
- `json-output.md` - `json.dump` options (`ensure_ascii`, `indent`, `separators`, `sort_keys`), `pathlib`, and deterministic output.
- `pipeline-design.md` - one entry point, idempotent steps, and failing the build with a non-zero exit code (`sys.exit`, `argparse`, `pathlib`).
