# Pyodide performance

Notes from the official Pyodide docs, stable (314.0.8), read 2026-11-30. Items marked "project guidance" are our own conclusions, not statements from the docs.

## What gets downloaded

From the "Downloading and deploying" page, the files needed to start Pyodide are:

| File | Role (quoted) |
| --- | --- |
| `pyodide.mjs` | "A small JS loader shim which exports loadPyodide. It manages downloading the runtime and handling user settings." |
| `pyodide.js` | "Exports loadPyodide on globalThis. Legacy support... Prefer pyodide.mjs." |
| `pyodide.asm.mjs` | "The JavaScript half of the main 'binary'." |
| `pyodide.asm.wasm` | "The WebAssembly half of the main 'binary'." |
| `python_stdlib.zip` | "The Python Standard Library for pyodide... Mounted directly into the Pyodide FS and imported using ZipImporter." |
| `pyodide-lock.json` | "Lockfile for Python packages, used by pyodide.loadPackage and micropip.install. Necessary in all cases." |

After that, each package is one more download. For PixelPulse that is the `nltk` wheel plus its dependencies (for example `regex`), then our NLTK data zip.

Size facts from the docs: "The full distribution is quite large (200+ megabytes)." That is every package together. A page only downloads the core files and the packages it asks for.

Unverified: the docs pages we read give no number for the core download size or the startup time. Measure it in the browser Network tab and write the measured number in the README. Do not quote a number from memory.

## Lazy load on user click (project guidance)

The home page shows precomputed JSON charts and needs no Python. So:

- Do not put the Pyodide `<script>` tag in the page head.
- Start loading only when the visitor uses the "Analyze your own review" box (click on the button, or focus on the text box).
- Show a status message while it loads ("Loading Python, this takes a few seconds the first time") in an `aria-live` region.
- Keep one promise and reuse it, so a second click does not start a second download.

```js
let pyodideReady = null;
function ensurePyodide() {
  if (!pyodideReady) {
    pyodideReady = (async () => {
      const { loadPyodide } = await import(
        "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs"
      );
      const pyodide = await loadPyodide({ packages: ["nltk"] });
      // fetch NLTK data zip, unpackArchive, run setup code here
      return pyodide;
    })();
  }
  return pyodideReady;
}
```

The dynamic `import()` is standard JavaScript. The module URL is the one the Pyodide docs use.

## Web workers

From the web worker page: "A lot of Python programs do long-running synchronous computations. Running them in the main thread blocks the UI. Using a web worker is advantageous because the Python code runs in a separate thread from your UI and does not impact your application's responsiveness."

Rules from that page:

- "Pyodide requires a module-type worker because `pyodide.asm.mjs` is an ES module. Classic workers using `importScripts()` are not supported." Create it with `new Worker("worker.mjs", { type: "module" })`.
- A worker cannot touch the DOM. Send text in and results out with `postMessage`.

Worker example from the docs (shortened):

```js
// webworker.mjs
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

let pyodideReadyPromise = loadPyodide();

self.onmessage = async (event) => {
  const pyodide = await pyodideReadyPromise;
  const { id, python, context } = event.data;
  await pyodide.loadPackagesFromImports(python);
  const dict = pyodide.globals.get("dict");
  const globals = dict(Object.entries(context));
  try {
    const result = await pyodide.runPythonAsync(python, { globals });
    self.postMessage({ result, id });
  } catch (error) {
    self.postMessage({ error: error.message, id });
  }
};
```

Project guidance: analyzing one short review with NLTK is fast after startup, so the main thread is acceptable for a first version. The slow part is startup. Move to a worker if the page freezes during load. Only plain data (strings, JSON) crosses `postMessage`.

## Caching

- The pinned CDN URL is the "Recommended, cached by the browser" form. The `dev` URL is "Re-deployed for each commit on main, no browser caching, should only be used for testing".
- Because the version is in the URL, a repeat visit reuses the cached files. Changing the version means a full new download.
- Self-hosting is possible: "Any service that hosts static files and that correctly sets the WASM MIME type and CORS headers will work." For PixelPulse the CDN is simpler and keeps the repo small.
- Our own NLTK data zip is served by Netlify. Give it a cache header in `netlify.toml` (see the netlify-engineer notes).

## Checklist

1. Version pinned in the URL: `v314.0.8`.
2. Pyodide is not requested until the visitor asks for live analysis.
3. One shared load promise.
4. A visible and announced loading state, and a clear error message if the load fails.
5. Setup work (imports, `SentimentIntensityAnalyzer()`) runs once, not per click.
6. Measured first-load time and size recorded in the README.

## Sources

- https://pyodide.org/en/stable/usage/downloading-and-deploying.html
- https://pyodide.org/en/stable/usage/webworker.html
- https://pyodide.org/en/stable/usage/api/js-api.html
- https://pyodide.org/en/stable/usage/loading-packages.html
