# PixelPulse team review: 2026-11-30

Coordinator: `orchestrator` (Rook). Three experts ran in parallel: `qa-engineer` (Glitch), `nlp-evaluator` (Sage) and `technical-writer` (Quill). Each one read its own knowledge folder first and reported to Rook. Each was allowed to fix small, safe problems only in files its role owns.

## Final check (run by Rook after all three finished)

- `.venv/Scripts/python pipeline/build.py`: **passed**. It printed `done in 7.6s` with 300 reviews, NLTK labels 207 positive, 15 neutral and 78 negative, 327 spaCy entities, 732 pairs and 22 aspects.
- `.venv/Scripts/python -m pytest -q`: **33 passed in 4.77s**. That is 29 existing tests plus 4 new ones from Glitch.
- Nothing was committed or pushed. `data/reviews.json` and `data/ner_gold.json` were not changed. No dependencies were added.

## qa-engineer (Glitch)

**Knowledge used:** `knowledge/qa-engineer/README.md`, `test-checklist.md`, `browser-smoke-tests.md`, `pytest-basics.md`.

**What was checked**
- The build and the tests.
- `site/index.html`, `site/team.html`, `site/resources.html`.
- `site/assets/app.js`, `live.js`, `team.js`.
- Every HTML-insertion call in the JS.
- The published displaCy HTML and SVG.
- Review ids in the published JSON.
- Skip link, focus ring, reduced motion and `lang` attributes.

**What was found**
- **Markup injection: nothing exploitable found.**
  - The only `innerHTML` uses are `app.js:124` and `app.js:136`. Both insert displaCy output that was built at build time.
  - Glitch confirmed that displaCy escapes hostile text such as `<script>` and `<img onerror>`.
  - The published output uses only safe tags and has no `on*=` or `javascript:`.
  - Review and visitor text go through `createTextNode`.
- **Low:** the "Which reviews" filter buttons have no `aria-pressed`, so screen readers can't tell which one is selected. This is at `index.html:84-86` and `team.html:59-62`. Owner: frontend-engineer.
- **Low:** `#live-out` (`index.html:194`) is not a live region. Screen-reader users hear "Done." but not the verdict. Owners: frontend-engineer and pyodide-engineer (`live.js:102-103`).
- **Low:** inline styles in `app.js` read `ENT_COLORS[t.label]`. An unknown label gives `undefined`. This is cosmetic only.
- **Low:** two `claude.ai/artifact/...` links on `resources.html` may not be public. They were not opened.
- **No issues:** all ids and fetch paths match, there are no user or product ids in the published JSON, and the heading order is correct.
- **Not tested:** nothing was checked in a real browser. That leaves out rendered contrast, the 360px layout, console errors and the live Pyodide box. Playwright is not a project dependency.

**What was fixed**
- Added `tests/test_markup_safety.py` with 4 tests:
  - Hostile text sent through the displaCy renderers comes out escaped.
  - The published displaCy HTML and SVG use only allowed tags.
  - No new `innerHTML`-style call appears in the site JS.

## nlp-evaluator (Sage)

**Knowledge used:** `knowledge/nlp-evaluator/README.md`, `evaluation-method.md`, `ner-error-types.md`, `vader-limits.md`.

**What was checked:** every number in `reports/evaluation.md` and in the README Results section, compared with `reports/build-report.md` and `site/data/summary.json`. This covered accuracy, macro F1, the confusion matrix, means per star, the NER before and after figures, ruler precision and the aspect counts. Sage also checked whether the conclusions are fair.

**What was found**
- **Almost every number matches.** That includes 57.3% (172/300), 69.6% (167/240), macro F1 0.456, the matrix, 8/55, 8/39, 46/46, 186 ruler patterns, 732 pairs, 278 scored pairs and 22 aspects.
- **High:** the entity fix round was tuned on the same gold sample it is measured on. The jargon filter lists gold entries such as USB, RGB, FPS and DLC. So the "after" model precision of 8/39 (20%) is in-sample and optimistic.
- **Medium:** the NER "before" column is not the real starting state. `evaluate_ner` only turns off the jargon filter, and the new ruler patterns stay on. The ruler's one recorded mistake ("steam") drops out silently, and the columns add up to 101 and 85 instead of 102. Owner: build-pipeline-engineer (`pipeline/build.py`).
- **Medium:** the README says "The EntityRuler was right on 46 of 46… Adding domain rules matters more than the model here." That overstates it: there is one known ruler mistake, and recall was never measured. Owner: technical-writer. **Still open.**
- **Low:** the 3-star mean compound was +0.23, but it should be +0.22 (the source says 0.2246). The text said the mean rises with the stars, but 2-star and 3-star are level.
- **Low:** `evaluation.md` had no per-class precision and recall for neutral and negative. The comparison with the VADER paper did not say the setups differ.
- **Low:** the README Results section does not say that stars are a weak proxy, or that the 69.6% figure leaves out 3-star reviews. The linked `evaluation.md` does say both.
- **None:** mistakes are reported, not just wins, and the sentiment conclusions are fair for 300 reviews.

**What was fixed** (in `reports/evaluation.md` only)
- The 3-star mean is now +0.22, and the trend sentence is corrected.
- Added the per-class precision, recall and F1 table, copied from `build-report.md`.
- Added a caveat that the paper comparison uses a different setup.
- Added three caveats under the entity table: the "after" figure is in-sample, the "before" figure is not the real starting state, and the samples are small.
- "A review" is now "two reviews", for the 4-star negatives.

## technical-writer (Quill)

**Knowledge used:** `knowledge/technical-writer/README.md`, `readme-structure.md`, `plain-language.md`. Quill also cross-checked against notes from the netlify-engineer, build-pipeline-engineer and nltk-expert.

**What was checked**
- Every command and path in `README.md` and `CLAUDE.md` against the repository.
- The `netlify.toml` build command, publish folder and Python version.
- The agent names.
- Every http(s) URL in the repo, compared with `site/resources.html`.
- Commands were checked by reading the files, not by running them.

**What was found**
- **Medium:** the README activate line was the bash form, which does not work in PowerShell.
- **Medium:** the README said "27 tests", a number that is not in any build output.
- **Medium:** `resources.html` was missing links the project relies on:
  - the spaCy model release
  - the nltk and spacy PyPI pages
  - the Pyodide CDN file
  - the VADER paper
  - Google Fonts
  - pytest
  - the Netlify deploy quickstart
  - the raw dataset file
  - `.claude/agents`
- **Medium (unverified):** the README says "the dataset's site does not state a licence", but no knowledge note supports that. Owner: dataset-curator.
- **Low:** the README rounded the accuracy figures to 57% and 70%.
- **Low:** the Resources text said Netlify Functions cannot run Python, which is stronger than the docs show.
- **Low:** a Netlify UI label in the deploy step was out of date.
- **Low:** the README folder map does not mention `data/raw/` or `.nltk_data/`.
- **Low (`CLAUDE.md`, not edited):** these files have no owner in the ownership table:
  - `site/team.html`
  - `site/assets/team.js`
  - `reports/build-report.md`
  - `data/raw/`
- **None:** every other path exists, and the Pyodide version `v314.0.8` is the same everywhere.

**What was fixed**
- `README.md`:
  - The activate line now uses PowerShell.
  - Removed the "27 tests" count.
  - Accuracy now reads 57.3% and 69.6%.
  - Updated the Netlify import label.
- `site/resources.html`:
  - Added the 9 missing link groups and a Fonts panel.
  - Reworded the Netlify Functions, VADER and Hugging Face lines.

## Still open, routed to owners

1. **build-pipeline-engineer (Crank):** make `evaluate_ner` report gold entries it could not match, and measure a true "before" from a saved list of entities taken before the fix.
2. **spacy-expert (Dex) and nlp-evaluator (Sage):** measure the jargon filter again on a new entity sample that was not used for tuning.
3. **technical-writer (Quill):**
   - Soften "Adding domain rules matters more than the model here."
   - Add the weak-proxy caveat and the 3-star exclusion to the README Results section.
4. **frontend-engineer (Pixel) and pyodide-engineer (Wasabi):**
   - Add `aria-pressed` to the filter buttons.
   - Announce the live verdict to screen readers.
5. **dataset-curator (Sift):** check the licence statement against the dataset site.
6. **meta-agent (Forge):** add owners in `CLAUDE.md` for `team.html`, `team.js`, `build-report.md` and `data/raw/`.
7. **qa-engineer (Glitch):**
   - Run a browser smoke test.
   - Open the new Resources links and the two claude.ai artifact links to confirm they work.
