# Writing JSON output

Notes from the official Python documentation (`json` and `pathlib` modules, Python 3.15.2 docs), read 2026-11-30.

## json.dump

Signature from the docs:

```python
json.dump(obj, fp, *, skipkeys=False, ensure_ascii=True, check_circular=True,
          allow_nan=True, cls=None, indent=None, separators=None,
          default=None, sort_keys=False, **kw)
```

`json.dumps` takes the same options and returns a `str` instead of writing to a file.

## The options that matter here

| Option | What the docs say |
| --- | --- |
| `ensure_ascii` | "If `True` (the default), the output is guaranteed to have all incoming non-ASCII and non-printable characters escaped. If `False`, all characters will be outputted as-is, except for the characters that must be escaped: quotation mark, reverse solidus, and the control characters U+0000 through U+001F." |
| `indent` | "If a positive integer or string, JSON array elements and object members will be pretty-printed with that indent level... If `None` (the default), no newlines are inserted." |
| `separators` | "A two-tuple: `(item_separator, key_separator)`. If `None` (the default), *separators* defaults to `(', ', ': ')` if *indent* is `None`, and `(',', ': ')` otherwise. For the most compact JSON, specify `(',', ':')` to eliminate whitespace." |
| `sort_keys` | "If `True`, dictionaries will be outputted sorted by key. Default `False`." |
| `allow_nan` | "If `False`, serialization of out-of-range `float` values (`nan`, `inf`, `-inf`) will result in a `ValueError`, in strict compliance with the JSON specification. If `True` (the default), their JavaScript equivalents (`NaN`, `Infinity`, `-Infinity`) are used." |
| `default` | "A function that is called for objects that can't otherwise be serialized. It should return a JSON encodable version of the object or raise a `TypeError`." |

What to choose:

- `ensure_ascii=False`: reviews contain accents, curly quotes, and emoji. With the default, each becomes a `\uXXXX` escape, which is valid but larger and hard to read. With `False`, open the file with `encoding="utf-8"`.
- `allow_nan=False`: `NaN` is not valid JSON, and `JSON.parse` in the browser throws on it. With `False`, a bad number fails the build instead of breaking the page.
- `sort_keys=True`: stable key order.
- Site data: `separators=(",", ":")` and no indent, for the smallest file. Debug copies: `indent=2`.

## Keys become strings

"Keys in key/value pairs of JSON are always of the type `str`. When a dictionary is converted into JSON, all the keys of the dictionary are converted to strings." So `{5: "x"}` comes back as `{"5": "x"}`. Use string keys from the start (for example star ratings as `"5"`), or use a list of objects.

## pathlib

| Call | Description (quoted) |
| --- | --- |
| `Path.mkdir(mode=0o777, parents=False, exist_ok=False)` | "Create a new directory at this given path." |
| `Path.write_text(data, encoding=None, errors=None, newline=None)` | "Open the file pointed to in text mode, write *data* to it, and close the file." |
| `Path.read_text(encoding=None, errors=None, newline=None)` | "Return the decoded contents of the pointed-to file as a string." |
| `Path.open(mode='r', buffering=-1, encoding=None, errors=None, newline=None)` | Opens the file "like the built-in `open()` function does." |
| `Path.exists()` | "Return `True` if the path points to an existing file or directory". |
| `Path.glob(pattern)` | "Glob the given relative *pattern* in the directory represented by this path". |
| `Path.resolve(strict=False)` | "Make the path absolute, resolving any symlinks." |
| `/` operator | "The slash operator helps create child paths, like `os.path.join()`." |

`mkdir` flags:

- "If *parents* is true, any missing parents of this path are created as needed".
- "If *exist_ok* is true, `FileExistsError` will not be raised unless the given path already exists in the file system and is not a directory (same behavior as the POSIX `mkdir -p` command)."

`mkdir(parents=True, exist_ok=True)` is safe to run again and again. That is what an idempotent build needs.

The `newline` parameter of `write_text` was added in Python 3.10.

## One helper for every output file (project example)

```python
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "site" / "data"

def write_json(name: str, data) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    text = json.dumps(
        data,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    path.write_text(text + "\n", encoding="utf-8", newline="\n")
    return path
```

- Paths are built from `__file__`, not from the current folder. The script then works from any working directory, on Windows and on the Netlify Linux image.
- `encoding="utf-8"` is explicit. The Windows default encoding is not UTF-8.
- `newline="\n"` keeps line endings the same on Windows and Linux.

## Deterministic output

The same input must give byte-identical JSON. Then a Git diff shows real changes only, and tests can compare files.

1. `sort_keys=True` for dictionaries.
2. Sort every list whose order has no meaning, with an explicit key (for example by review id). Never rely on `set` order.
3. Round floats before writing: `round(score, 4)`.
4. No timestamps, random values, or machine paths inside data files. If a build time is wanted, put it in a separate small file.
5. Fix any random seed.
6. Same library versions everywhere (see `requirements-pinning.md`).

## Sources

- https://docs.python.org/3/library/json.html
- https://docs.python.org/3/library/pathlib.html
