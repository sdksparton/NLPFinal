# README structure

Notes from GitHub Docs "About the repository README file" and the Google developer documentation style guide, read 2026-11-30. The PixelPulse outline at the end is project guidance.

## What a README is for

GitHub Docs: a README tells "other people why your project is useful, what they can do with your project, and how they can use it."

A README typically includes (quoted list):

- "What the project does"
- "Why the project is useful"
- "How users can get started with the project"
- "Where users can get help with your project"
- "Who maintains and contributes to the project"

Scope: "A README should only contain information necessary for developers to get started using and contributing to your project. Longer documentation is best suited for wikis." For this project, longer material goes in a `docs/` folder or in the knowledge folders, and the README links to it.

## Where GitHub looks

- "If you put your README file in your repository's hidden `.github`, root, or `docs` directory, GitHub will recognize and automatically surface your README to repository visitors."
- "If a repository contains more than one README file, then the file shown is chosen from locations in the following order: the `.github` directory, then the repository's root directory, and finally the `docs` directory."

Put the main `README.md` in the repo root. Do not add a `README.md` inside `.github/`, because it would be shown instead of the root one. The `README.md` files inside `knowledge/<agent>/` are folder indexes. They do not compete with the root README.

## Navigation features GitHub gives for free

- Table of contents: "GitHub will automatically generate a table of contents based on section headings." It is the "Outline" menu icon at the top of the rendered file. A hand-written table of contents is optional.
- Section links: "You can link directly to any section that has a heading." Hover over a heading to see its anchor.
- Size limit: "any content beyond 500 KiB will be truncated."

## Relative links

Use relative links for files inside the repo, so links work on every branch and in every clone. Example from GitHub Docs:

```text
[Contribution guidelines for this project](docs/CONTRIBUTING.md)
```

The same goes for images: `![Screenshot of the dashboard](docs/screenshot.png)`. Every image needs alt text. The Google guide lists "Provide alt text" under Images.

## Style rules that apply to a README

From the Google style guide highlights:

- "Use sentence case for document titles and section headings." Write "Run the build locally", not "Run The Build Locally".
- "Use numbered lists for sequences." Setup steps are a numbered list.
- "Use bulleted lists for most other lists."
- "Put code-related text in code font." File names, commands, and package names go in backticks.
- "Put UI elements in bold." For example: choose **Add new project**.
- "Use descriptive link text." Write "see the Netlify deploy log", not "click here".
- "Put conditions before instructions, not after." Write "If the build fails, retry without the cache."
- "Use unambiguous date formatting." Write 2026-11-30 or November 30, 2026. Do not write 11/30/26.

## Outline for the PixelPulse README (project guidance)

1. **Title and one-sentence description.** What it is and who it is for. Link to the live Netlify site in the first screen of text.
2. **What it does.** Three to five bullets: precomputed analysis of about 300 reviews, charts, the "Analyze your own review" box.
3. **How it works.** A short paragraph and a small diagram or list: reviews to Python (NLTK and spaCy) at Netlify build time, to static JSON, to plain HTML, CSS, and JS; plus NLTK in the browser through Pyodide. Say why spaCy is build-time only.
4. **Run it locally.** Numbered steps with exact commands: create a virtual environment, `pip install -r requirements.txt`, run the build command, start a local server, open the URL. State the Python version.
5. **Run the tests.** The exact `pytest` commands for the fast tests and for the browser tests.
6. **Deploy.** How a push to `main` triggers Netlify, where the settings live (`netlify.toml`), and where to read the deploy log.
7. **Project structure.** A short tree of the top-level folders with one line each.
8. **The agent team.** The 13 subagents, where their files live (`.claude/agents/`, `.claude/skills/`, `knowledge/`), and one line on what each owns.
9. **NLP methods and results.** Which NLTK and spaCy features are used, the evaluation numbers from the nlp-evaluator, and the known limits (sarcasm, mixed reviews).
10. **Data source and license.** Where the reviews came from and the terms of use.
11. **Credits and help.** Author, course, and how to report a problem.

Rules for filling it in:

- Every command in the README has been run exactly as written, from a fresh clone.
- Every number (review count, accuracy, load time) comes from the build output or a test, with the date it was measured.
- Do not describe a feature that is not built. "Don't pre-announce anything in documentation" (Google highlights).
- One screenshot near the top helps. Give it alt text that says what the chart shows.
- Keep sections short. Link to `docs/` or `knowledge/` for depth.

## Final check

1. Open the rendered README on GitHub, not only in the editor.
2. Click every link.
3. Follow the local setup steps on a clean machine or a fresh virtual environment.
4. Read the first two sentences alone. They must say what the project is.

## Sources

- https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes
- https://developers.google.com/style/highlights
- https://developers.google.com/style/procedures
