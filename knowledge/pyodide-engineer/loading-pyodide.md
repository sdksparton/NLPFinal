# Loading Pyodide in the browser

Notes from the official Pyodide docs, stable channel, read 2026-11-30.

## Current stable version

- The stable docs are titled "Version 314.0.8". That is the current stable Pyodide release.
- Pyodide changed its version scheme: releases used to be 0.27, 0.28, 0.29; the series after 0.29.x is 314.0.x. The docs version switcher lists 314.0.0 to 314.0.8 directly above 0.29.4.
- The docs for this version link to the Python 3.14 standard library, so Pyodide 314 ships Python 3.14.
- Always pin the full version in the URL. Never use a floating URL in production.

## CDN URLs

```
https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.js     classic script, puts loadPyodide on globalThis
https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs    ES module, exports loadPyodide
https://cdn.jsdelivr.net/pyodide/v314.0.8/full/               base folder (the indexURL)
https://cdn.jsdelivr.net/pyodide/dev/full/                    dev build, testing only, no browser caching
```

The deploy docs describe `pyodide.js` as "Legacy support for people who can't use es6 modules for whatever reason. Prefer pyodide.mjs." Both work. The quickstart page still uses `pyodide.js`.

## Minimal page (quoted from the quickstart)

```html
<!doctype html>
<html>
  <head>
      <script src="https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.js"></script>
  </head>
  <body>
    <script type="text/javascript">
      async function main(){
        let pyodide = await loadPyodide();
        console.log(pyodide.runPython(`
            import sys
            sys.version
        `));
        pyodide.runPython("print(1 + 2)");
      }
      main();
    </script>
  </body>
</html>
```

## ES module form

```js
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";
const pyodide = await loadPyodide();
```

This import line is the one the web worker page of the docs uses.

## loadPyodide(options)

Signature: `loadPyodide(options={})`. "Load the main Pyodide wasm module and initialize it." It returns a promise, so `await` it.

Options (descriptions quoted from the JavaScript API page):

| Option | Description |
| --- | --- |
| `indexURL` | "The URL from which Pyodide will load the main Pyodide runtime and packages." |
| `packages` | "A list of packages to load as Pyodide is initializing." |
| `stdout(msg)` | "Override the standard output callback." |
| `stderr(msg)` | "Override the standard error output callback." |
| `lockFileURL` | "The URL from which Pyodide will load the Pyodide pyodide-lock.json lock file." |
| `env` | "Environment variables to pass to Python." |
| `packageCacheDir` | "The file path where packages will be cached in node." (Node only) |
| `fullStdLib` | "Deprecated: This option has no effect." |

When you load from the CDN script, you do not need to pass `indexURL`: the loader fetches the runtime from the folder it came from. Set `indexURL` only when you self-host the files in another folder. (The quickstart passes no options at all.)

## Load once, reuse the promise

`loadPyodide()` downloads and starts a whole Python interpreter. Call it once and keep the promise:

```js
let pyodideReady = null;
function getPyodide() {
  if (!pyodideReady) {
    pyodideReady = loadPyodide({ packages: ["nltk"] });
  }
  return pyodideReady;
}
```

This pattern (keep `pyodideReadyPromise`, `await` it in every handler) is the same one the docs use in the web worker example.

## Other things on the `pyodide` object

- `pyodide.version` - "The Pyodide version." Useful for a smoke test.
- `pyodide.setStdout(options)` / `pyodide.setStderr(options)` - change output handlers after loading.

## Local testing

The FAQ says a page opened as `file:///...` cannot load data files: "For security reasons JavaScript in the browser is not allowed to load local data files". Serve the folder with a web server (`python -m http.server`) when testing.

## Sources

- https://pyodide.org/en/stable/usage/quickstart.html
- https://pyodide.org/en/stable/usage/api/js-api.html
- https://pyodide.org/en/stable/usage/downloading-and-deploying.html
- https://pyodide.org/en/stable/usage/webworker.html
- https://pyodide.org/en/stable/usage/faq.html
