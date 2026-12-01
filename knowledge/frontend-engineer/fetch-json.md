# Loading JSON with fetch

Notes from MDN "Using the Fetch API", read 2026-11-30.

## The basic pattern (quoted from MDN)

```js
async function getData() {
  const url = "https://example.org/products.json";
  try {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`Response status: ${response.status}`);
    }

    const result = await response.json();
    console.log(result);
  } catch (error) {
    console.error(error.message);
  }
}
```

## The rule that causes most bugs

MDN: "The `fetch()` function will reject the promise on some errors, but not if the server responds with an error status like `404`: so we also check the response status and throw if it is not OK."

- A missing file (404) does not throw by itself. `await fetch(url)` succeeds and returns a response with `ok === false`.
- Always check `response.ok` before reading the body.
- On Netlify, a wrong path can return the HTML of a 404 page. `response.json()` on HTML throws a `SyntaxError`. The `ok` check catches this first and gives a clearer message.

## Reading the body

MDN: "Note that like `fetch()` itself, `json()` is asynchronous, as are all the other methods to access the response body content."

- `await response.json()` parses JSON.
- `await response.text()` gives a string.
- `await response.arrayBuffer()` gives bytes (used for the NLTK data zip that goes to Pyodide).
- A body can be read only once. Read it one time and keep the result in a variable. (Standard Fetch behavior. This sentence is not quoted from the excerpt of the MDN page we took.)

## Three kinds of failure

| Failure | How it shows up | What to tell the visitor |
| --- | --- | --- |
| Network error (offline, DNS, blocked) | `fetch` rejects, caught by `catch` | "Could not load the data. Check your connection and try again." |
| HTTP error (404, 500) | `response.ok` is `false` | "The data file is missing." (this is a build bug) |
| Bad JSON | `response.json()` rejects with `SyntaxError` | Same message. Log the details to the console. |

## A helper for PixelPulse (project example)

```js
async function loadJSON(path) {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error(`${path}: HTTP ${response.status}`);
  }
  return response.json();
}

async function init() {
  const status = document.querySelector("#status");
  try {
    const [summary, reviews] = await Promise.all([
      loadJSON("data/summary.json"),
      loadJSON("data/reviews.json"),
    ]);
    renderSummary(summary);
    renderReviews(reviews);
    status.textContent = "";
  } catch (error) {
    console.error(error);
    status.textContent = "Could not load the review data. Reload the page to try again.";
  }
}

init();
```

- `Promise.all` loads both files at the same time. It rejects as soon as one fails.
- Use relative paths (`data/summary.json`), so the site also works on a Deploy Preview URL and on a local server.
- File names here are placeholders. The real names come from the build-pipeline-engineer.
- The `#status` element is an `aria-live` region (see `accessibility.md`). Create it in the HTML, empty, before the script runs.

## Cancelling a request

MDN example with `AbortController`:

```js
const controller = new AbortController();

const response = await fetch("https://example.org/get", {
  signal: controller.signal,
});

controller.abort();
```

Useful if the visitor leaves a view while a large file is loading. Not needed for the first version.

## Rules for this project

1. The page shows the charts from static JSON. It must not wait for Pyodide.
2. Show a loading state first, then replace it. Never leave a blank area.
3. Every `fetch` has an `ok` check and a `try`/`catch`.
4. The console stays clean on the happy path. The QA smoke test fails on any console error.
5. Do not use `innerHTML` with review text. Use `textContent`, so review text can never run as HTML.
6. Opening `index.html` as a `file://` URL will make `fetch` fail. Run a local server (`python -m http.server`) for testing.

## Sources

- https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch
