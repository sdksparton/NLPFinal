# Plain language

Notes from the Google developer documentation style guide (highlights, procedures, and word list pages), read 2026-11-30.

## The highlights list

Tone and content:

- "Be conversational and friendly without being frivolous."
- "Don't pre-announce anything in documentation."
- "Use descriptive link text."
- "Write accessibly."
- "Write for a global audience."

Language and grammar:

- "Use second person: 'you' rather than 'we.'"
- "Use active voice: make clear who's performing the action."
- "Use standard American spelling and punctuation."
- "Put conditions before instructions, not after."

Formatting, punctuation, and organization:

- "Use sentence case for document titles and section headings."
- "Use numbered lists for sequences."
- "Use bulleted lists for most other lists."
- "Use description lists for pairs of related pieces of data."
- "Use serial commas."
- "Put code-related text in code font."
- "Put UI elements in bold."
- "Use unambiguous date formatting."

Images:

- "Provide alt text."
- "Provide high-resolution or vector images when practical."

## Before and after examples (ours)

| Rule | Not recommended | Recommended |
| --- | --- | --- |
| Second person | We can run the build with one command. | Run the build with one command. |
| Active voice | The JSON files are written by the build script. | The build script writes the JSON files. |
| Condition first | Retry without the cache if the build fails. | If the build fails, retry without the cache. |
| Serial comma | NLTK, spaCy and Pyodide | NLTK, spaCy, and Pyodide |
| Code font | Edit the netlify.toml file. | Edit the `netlify.toml` file. |
| Descriptive link | Click here for the docs. | See the Pyodide package list. |

## Word list

Guidance quoted or summarized from the Google word list:

| Word | Guidance |
| --- | --- |
| simple, simply, easy, easily | "What might be simple for you might not be simple for others. Try eliminating this word from the sentence". |
| just | "Avoid. Usually, just is a filler word that you can delete without affecting your meaning." |
| please | "Don't use please in the normal course of explaining how to use a product". Do not use "please note". |
| utilize | "Don't use utilize when you mean use." |
| leverage | "Avoid using if you mean use." Use a precise term: use, build on, take advantage of. |
| e.g. | "Don't use. Instead, use phrases like for example or such as." |
| i.e. | "Don't use. Instead, use phrases like that is." |
| etc. | "Avoid using etc., and so forth, and and so on wherever possible." |
| in order to | "Avoid in order to; instead, use to." Keep it only when it makes the meaning clearer. |
| allows you to | "Don't use. Instead, use lets you." |
| should | "Generally avoid. Because should is ambiguous by definition, it can be problematic." Say "must" for a requirement, or state the fact. |
| click | "Don't use click on." Write "Click **OK**." |
| log in | "For the verb form, sign in is generally better." |
| data | "Use data as singular, not plural; the data is, not the data are." |

## Procedures

From the procedures page:

- "A procedure is a sequence of numbered steps for accomplishing a task."
- Introduce it: "In most cases, introduce a procedure with an introductory sentence. This introductory sentence should provide context to the reader that isn't part of the section heading. Don't simply repeat the heading".
- "In general, use one step for each action."
- "Make sure that the first sentence in a procedural step includes an imperative verb."
- Location first: "Tell the reader where to complete an action - for example, in a particular tool or UI field - before you state the action."
- Goal first: "When a step includes a goal, state the goal before the action."
- Optional steps: "at the beginning of the step, type *Optional* followed by a colon."
- One step only: "you can write it as a normal sentence, or you can format it as a single bullet with its own introductory sentence."
- For a step with a command: describe the action first, then list the command.

Example in this style:

To build the site data on your computer, run these steps from the repo root.

1. Create a virtual environment:

   ```
   python -m venv .venv
   ```

2. Install the packages:

   ```
   pip install -r requirements.txt
   ```

3. Run the build:

   ```
   python build.py
   ```

4. Optional: To check the output, run the tests with `pytest`.

(The commands are placeholders for the real project commands.)

## Writing for a general reader

The graders and classmates may not know every term. Apply these rules (ours, in line with "Write accessibly" and "Write for a global audience"):

1. Define a term the first time it appears: "Pyodide (Python compiled to run in the browser)".
2. One idea per sentence. Split a sentence that has more than one "and" or "which".
3. Use the same word for the same thing every time. Do not switch between "build script", "pipeline", and "generator".
4. Prefer a short common word: "use" over "utilize", "start" over "initialize" (unless it is the technical term).
5. Give a number where there is one: "about 300 reviews", not "many reviews".
6. Say what was measured and when. Do not use vague praise words ("powerful", "robust", "seamless").
7. Avoid idioms and jokes that do not translate.
8. Describe what exists now. "Don't pre-announce anything in documentation."

## Describing NLP results honestly

- State the method: "NLTK's VADER sentiment analyzer", "spaCy's `en_core_web_sm` model".
- State the limit: "Sentiment scores are estimates. The analyzer misreads sarcasm."
- State the evidence: "On 300 reviews, the label matched the star rating in N cases (measured on DATE)." Fill in N and DATE from the nlp-evaluator's report. Never invent a number.

## Checklist before publishing any page

1. Headings are in sentence case.
2. Steps are numbered, each with one action and an imperative verb.
3. Commands, file names, and code are in code font.
4. No "simply", "just", "easy", "please note", "e.g.", "i.e.", or "etc.".
5. Links say where they go.
6. Images have alt text.
7. Dates are unambiguous.
8. Every claim can be traced to a test, a build log, or a source.

## Sources

- https://developers.google.com/style/highlights
- https://developers.google.com/style/procedures
- https://developers.google.com/style/word-list
