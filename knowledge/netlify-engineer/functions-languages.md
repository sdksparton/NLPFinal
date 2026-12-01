# Netlify Functions: languages

Notes from the official Netlify docs, read 2026-11-30.

## Short answer

Netlify Functions are written in TypeScript, JavaScript, or Go. Python is not offered. PixelPulse cannot run NLTK or spaCy in a Netlify Function.

## What the docs show

- The "Get started with functions" page has three language tabs: **TypeScript**, **JavaScript**, **Go**. No Python tab.
- The page description reads: "Create your first Netlify function in TypeScript or JavaScript, with options for using AI agents and testing locally."
- The scheduled functions page separates "TypeScript and JavaScript" from "a function language other than TypeScript or JavaScript" (that other language is Go).
- Python does not appear on the Functions pages we read. The only Python on Netlify is on the build image, at build time (see `python-at-build.md`).

Wording to use in the README: "Netlify Functions support TypeScript, JavaScript, and Go. The docs list no Python runtime." That states what the docs show without claiming more.

## Basics of a function (for reference only)

Default folder: `netlify/functions` (relative to the base directory). "Netlify will access the functions directory during every build, preparing and deploying each supported code file as a function."

TypeScript example from the docs:

```ts
import type { Config, Context } from "@netlify/functions"

export default async (req: Request, context: Context) => {
  return new Response("Hello, world!")
}

export const config: Config = {
  path: "/hello",
}
```

The function is then served at `https://<YOUR DOMAIN>/hello`. Example files use the `.mts` and `.mjs` extensions.

Config in `netlify.toml`:

```toml
[functions]
  directory = "myfunctions/"
  node_bundler = "esbuild"
```

Custom headers from `netlify.toml` do not apply to function responses. The function has to set its own headers.

## What this means for PixelPulse

The project needs Python NLP in two places. Neither uses Functions:

| Need | Where it runs | Why |
| --- | --- | --- |
| Analyze about 300 reviews with NLTK and spaCy | Python at Netlify build time, output written as static JSON | Python is on the build image. spaCy is fine there. |
| "Analyze your own review" box | NLTK in the browser through Pyodide | No Python function runtime on Netlify. Pyodide includes nltk. |

Results:

- The deployed site is static files only. There is no server code to keep running and no function usage to pay for.
- spaCy features (for example named entities) exist only for the precomputed reviews. The live box is NLTK only, because spaCy has no Pyodide build (see the pyodide-engineer notes).
- If someone proposes "just call a Python API", the answer is that it needs another host. That is out of scope for this project.

A JavaScript function could not help either: the NLP libraries the course requires are Python libraries.

## If a function is ever added

- Write it in TypeScript or JavaScript.
- Keep it out of the grading path. The site must work with no functions at all.
- On the credit-based plans, compute costs credits (see `deploy-from-git.md`).

## Sources

- https://docs.netlify.com/build/functions/get-started/
- https://docs.netlify.com/build/functions/overview/
- https://docs.netlify.com/build/functions/scheduled-functions/ (seen as a search result excerpt only, not opened in full)
- https://docs.netlify.com/build/configure-builds/overview/
- https://docs.netlify.com/build/configure-builds/file-based-configuration/
- https://docs.netlify.com/manage/routing/headers/
