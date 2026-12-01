# The Pyodide file system

Notes from the official Pyodide docs, stable (314.0.8), read 2026-11-30.

## What it is

"Pyodide includes a file system provided by Emscripten. In JavaScript, the Pyodide file system can be accessed through `pyodide.FS` which re-exports the Emscripten File System API."

- The default file system is MEMFS, "a virtual in-memory file system. The data stored in MEMFS will be lost when the page is reloaded."
- Python code sees it as a normal disk: `open()`, `pathlib.Path`, `os.listdir` all work on it.
- Python cannot see the visitor's real disk, and it cannot see files on our web server. A file has to be fetched and written into the virtual file system first.

## Reading and writing from JavaScript (quoted examples)

Read a file that Python wrote:

```js
pyodide.runPython(`
  from pathlib import Path

  Path("/hello.txt").write_text("hello world!")
`);

let file = pyodide.FS.readFile("/hello.txt", { encoding: "utf8" });
console.log(file); // ==> "hello world!"
```

Write a file for Python to read:

```js
let data = "hello world!";
pyodide.FS.writeFile("/hello.txt", data, { encoding: "utf8" });
pyodide.runPython(`
  from pathlib import Path

  print(Path("/hello.txt").read_text())
`);
```

## Making folders

The docs use `pyodide.FS.mkdirTree(path)` before mounting:

```js
let mountDir = "/mnt";
pyodide.FS.mkdirTree(mountDir);
```

`mkdirTree` creates the folder and any missing parents. `writeFile` does not create parent folders, so call `mkdirTree` first.

## Fetch a file with JavaScript and write it for Python

This combines `fetch` with the `FS.writeFile` call above. For a binary file, pass a `Uint8Array`:

```js
async function putFile(pyodide, url, path) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Fetch failed: ${response.status} ${url}`);
  const bytes = new Uint8Array(await response.arrayBuffer());
  const dir = path.slice(0, path.lastIndexOf("/"));
  pyodide.FS.mkdirTree(dir);
  pyodide.FS.writeFile(path, bytes);
}
```

(The helper is ours. The two `FS` calls and the fetch-then-write idea are from the docs.)

## pyodide.unpackArchive (the recommended way)

"If you are using Pyodide in the browser, you should download external files and save them to the virtual file system. The recommended way to do this is to zip the files and unpack them into the file system with `pyodide.unpackArchive()`":

```js
let zipResponse = await fetch("myfiles.zip");
let zipBinary = await zipResponse.arrayBuffer();
pyodide.unpackArchive(zipBinary, "zip");
```

- Signature: `pyodide.unpackArchive(buffer, format, options)`. "Unpack an archive into a target directory."
- Formats: `'bztar'`, `'gztar'`, `'tar'`, `'zip'`, and `'wheel'`.
- `options.extractDir`: "The directory to unpack the archive into."

The same thing from Python:

```js
await pyodide.runPythonAsync(`
  from pyodide.http import pyfetch
  response = await pyfetch("https://some_url/myfiles.zip")
  await response.unpack_archive()
`)
```

## How PixelPulse uses this (project note)

NLTK needs data files (for example the VADER lexicon). Plan:

1. The build pipeline puts one zip of the needed NLTK data in the publish folder, for example `/data/nltk_data.zip`.
2. In the browser, after `loadPyodide`, fetch the zip and call `pyodide.unpackArchive(buffer, "zip", { extractDir: "/nltk_data" })`.
3. In Python: `import nltk; nltk.data.path.append("/nltk_data")`.

Keep the zip folder layout the same as a normal `nltk_data` folder (`sentiment/vader_lexicon.zip` or the unzipped folder, `tokenizers/punkt_tab/...`). The NLTK layout is from NLTK, not from the Pyodide docs: check with the nltk-expert.

## Persistence

MEMFS is cleared on reload. The docs show `IDBFS` for data that should survive a reload:

```js
pyodide.FS.mount(pyodide.FS.filesystems.IDBFS, {}, mountDir);
```

PixelPulse does not need this. The browser HTTP cache already keeps the zip between visits.

## Local files

"For security reasons JavaScript in the browser is not allowed to load local data files (for example, `file:///path/to/local/file.data`)." Test through a local web server.

## Sources

- https://pyodide.org/en/stable/usage/file-system.html
- https://pyodide.org/en/stable/usage/accessing-files.html
- https://pyodide.org/en/stable/usage/api/js-api.html
- https://pyodide.org/en/stable/usage/faq.html
