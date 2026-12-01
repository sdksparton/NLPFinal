# PixelPulse test checklist

PROJECT-SPECIFIC. This file is not copied from any documentation. It is a checklist written for this app. Each section names the reference notes and official docs it relies on. File names, selectors, and thresholds are placeholders until the build-pipeline-engineer and frontend-engineer confirm them.

## How to use it

- Run sections A to C with `pytest -m "not browser"` before every push.
- Run section D with a local server before a deploy, and again against the live URL after it.
- Run sections E and F by hand once before submitting.
- Report each item as pass, fail, or not tested. Never report "all good" without the command output.

## A. Input data

Relies on: `pytest-basics.md` (fixtures, parametrize).

- [ ] The dataset file exists and loads without errors.
- [ ] Review count is in the expected range (about 300; fail under 250).
- [ ] Every review has an id, text, game title, and rating. No empty text.
- [ ] Ids are unique.
- [ ] Ratings are inside the allowed range.
- [ ] Text decodes as UTF-8. Accents and emoji survive a load and save round trip.

## B. Build pipeline

Relies on: build-pipeline-engineer notes (`pipeline-design.md`, `json-output.md`), Python docs for `sys.exit` and `json`.

- [ ] `python build.py` exits with code 0 on good input.
- [ ] It exits non-zero on a missing input file. Test with `main([...])` and `pytest.raises(SystemExit)`, or a subprocess and its return code.
- [ ] It exits non-zero on an empty input file.
- [ ] Running it twice gives byte-identical output files (idempotent and deterministic).
- [ ] It works from a different working directory.
- [ ] Every expected JSON file exists in the publish folder and is not empty.
- [ ] Every JSON file parses with `json.loads`.
- [ ] No `NaN` or `Infinity` in any JSON file (the browser's `JSON.parse` rejects them).
- [ ] The number of reviews in the output equals the number in the input.
- [ ] Percentages for negative, neutral, and positive add up to 100 within rounding.
- [ ] The NLTK data zip for the browser is in the publish folder.

## C. NLP correctness

Relies on: `pytest-basics.md` (parametrize, xfail). Expected values come from the nltk-expert, spacy-expert, and nlp-evaluator.

- [ ] Every compound score is between -1 and 1.
- [ ] A clearly positive sentence is labeled positive, a clearly negative one negative, and a plain factual one neutral (parametrized).
- [ ] The label thresholds are the documented ones, and the same in Python and in the browser code.
- [ ] Empty or whitespace-only text is handled without a crash.
- [ ] Very long text (5,000 characters) is handled.
- [ ] spaCy finds at least one entity in a sentence that names a known studio or platform.
- [ ] Known hard cases (sarcasm, mixed reviews) are recorded as `xfail`, not deleted.
- [ ] Agreement between the predicted label and the star rating is computed and written down, with the review count.

## D. Browser smoke test

Relies on: `browser-smoke-tests.md` (Playwright `page.on("console")`, `page.on("pageerror")`, `expect`).

- [ ] The home page returns HTTP 200 and has the expected title.
- [ ] No console message of type `error` during load.
- [ ] No uncaught page error.
- [ ] No response with status 400 or above (missing JSON, CSS, JS, favicon).
- [ ] At least one chart SVG is visible and contains bars.
- [ ] The number of review cards, or the total shown, matches the JSON.
- [ ] The page works at 360px width with no horizontal scroll (`page.set_viewport_size`).
- [ ] The page does not request Pyodide before the visitor uses the analyze box.

## E. "Analyze your own review" (Pyodide)

Relies on: `browser-smoke-tests.md` (long timeouts), pyodide-engineer notes.

- [ ] A loading message appears after the first click.
- [ ] A positive sample gives "Positive", and a negative sample gives "Negative".
- [ ] The browser score for a sample equals the build-time score for the same text, within rounding (same NLTK version line).
- [ ] A second analysis is fast and does not download Pyodide again.
- [ ] Empty input shows a helpful message and raises no error.
- [ ] Text with quotes, backslashes, newlines, and emoji works (the text is passed as a variable, not pasted into code).
- [ ] Text with HTML such as `<script>` is shown as text and does not run.
- [ ] With the network blocked for the CDN, the page shows an error message and the charts still work.

## F. Accessibility and content

Relies on: frontend-engineer notes (`accessibility.md`), data-viz-designer notes (`color.md`), WCAG 2.2.

- [ ] Every control can be reached and used with the keyboard, and focus is visible.
- [ ] The text box has a label. The button has a clear name.
- [ ] Loading and result messages are in an `aria-live` region that exists before it is updated.
- [ ] Text contrast is 4.5:1 or better. Chart bars are 3:1 or better against the background, in light and dark themes.
- [ ] Sentiment is shown with words as well as color.
- [ ] Each chart has a caption and a text or table alternative.
- [ ] Animation stops with `prefers-reduced-motion: reduce` (`page.emulate_media(reduced_motion="reduce")`).
- [ ] No placeholder text ("lorem ipsum", "TODO") on the page.

## G. Deploy

Relies on: netlify-engineer notes (`deploy-from-git.md`, `python-at-build.md`, `dependency-cache.md`).

- [ ] The Netlify deploy log shows the pinned Python version.
- [ ] The log shows the `pip install` of `requirements.txt` and the build command output.
- [ ] A deliberately broken build (on a branch or pull request) fails and does not replace the live site.
- [ ] Section D passes against the live URL.
- [ ] The JSON files on the live site are the new ones after a deploy (cache headers work).
- [ ] The README build steps work from a fresh clone and a fresh virtual environment.

## Bug report format

1. What was tested and the exact command.
2. Expected result.
3. Actual result, with the error text or a screenshot.
4. Which agent owns the fix (see the orchestrator's delegation playbook).

## Docs this checklist relies on

- https://docs.pytest.org/en/stable/how-to/fixtures.html
- https://docs.pytest.org/en/stable/how-to/parametrize.html
- https://docs.pytest.org/en/stable/how-to/usage.html
- https://docs.pytest.org/en/stable/reference/exit-codes.html
- https://playwright.dev/python/docs/intro
- https://playwright.dev/python/docs/api/class-page
- https://playwright.dev/python/docs/api/class-consolemessage
- https://playwright.dev/python/docs/test-assertions
- https://docs.python.org/3/library/sys.html
- https://docs.python.org/3/library/json.html
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html

## Sources

Project-specific file. The official pages it relies on are listed directly above. `page.set_viewport_size` and `page.emulate_media` are Playwright `Page` methods that were not part of the excerpts we read. Check their signatures at https://playwright.dev/python/docs/api/class-page before use.
