# displaCy

displaCy is spaCy's built-in visualizer. Two entry points (docs):

- `displacy.serve(doc, style="dep")`: "will spin up a simple web server". Not for a static site.
- `displacy.render(...)`: "If you don't need the web server and just want to generate the
  markup - for example, to export it to a file or serve it in a custom way". It "returns a
  string containing the markup". **Use render at build time.**

## displacy.render arguments (API)

| Name | Description |
| --- | --- |
| `docs` | Document(s) or span(s) to visualize: a `Doc`, a `Span`, a dict, or a list of them |
| `style` | `"dep"`, `"ent"` or `"span"` (v3.3). Defaults to `"dep"` |
| `page` | "Render markup as full HTML page. Defaults to False." |
| `minify` | "Minify HTML markup. Defaults to False." |
| `options` | Visualizer-specific options, e.g. colors |
| `manual` | "Don't parse Doc and instead expect a dict or list of dicts." Defaults to False |
| `jupyter` | Force or disable Jupyter mode. Detected automatically if None |
| RETURNS | "The rendered HTML markup. str" |

Pass `jupyter=False` in build scripts so a string is always returned (the docs do this when
exporting).

## Entities: style="ent"

```python
from spacy import displacy

options = {
    "ents": ["ORG", "PRODUCT", "WORK_OF_ART", "PERSON", "GAME", "PLATFORM"],
    "colors": {"GAME": "#7c3aed", "PLATFORM": "#0ea5e9"},
}
html = displacy.render(doc, style="ent", options=options, page=False, jupyter=False)
```

Named Entity Visualizer options:

| Name | Description |
| --- | --- |
| `ents` | "Entity types to highlight or None for all types (default)." |
| `colors` | "Color overrides. Entity types should be mapped to color names or values." |
| `template` | Format string that replaces the HTML for an entity span; can use `{bg}`, `{text}`, `{label}` |
| `kb_url_template` | Template for knowledge-base links (v3.2.1) |

- Custom ruler labels have no preset colour; give them one in `colors`.
- A title above the text: `doc.user_data["title"] = "Review 17"`.
- Output is a `<div class="entities">` with inline styles on `<mark>` elements, so it can be
  dropped into a page without extra CSS (observation from rendered output; inspect once).

## Dependencies: style="dep"

```python
svg = displacy.render(sent, style="dep", jupyter=False,
                      options={"compact": True, "distance": 110, "bg": "#ffffff", "color": "#111827"})
```

Dependency Visualizer options (defaults from the API table):

| Name | Default | Meaning |
| --- | --- | --- |
| `fine_grained` | False | Show `tag_` instead of `pos_` |
| `add_lemma` | False | Print lemmas in a row below the tokens |
| `collapse_punct` | True | Attach punctuation to tokens |
| `collapse_phrases` | False | Merge noun phrases into one token |
| `compact` | False | Square arrows, less space |
| `color` | "#000000" | Text colour (any CSS format) |
| `bg` | "#ffffff" | Background colour |
| `font` | "Arial" | Font family |
| `offset_x` | 50 | Left spacing in px |
| `arrow_stroke` | 2 | Arrow path width |
| `arrow_width` | 10 (8 compact) | Arrow head width |
| `arrow_spacing` | 20 (12 compact) | Spacing between arrows |
| `word_spacing` | 45 | Vertical spacing between words and arcs |
| `distance` | 175 (150 compact) | Distance between words in px |

The dep output is one `<svg>` per input. Long sentences get very wide (words x distance).
The docs' advice for long texts is to render sentence by sentence:

```python
sentence_spans = list(doc.sents)
html = displacy.render(sentence_spans, style="dep", jupyter=False)
```

For PixelPulse pick short sentences (under about 12 tokens) for the dependency demo and wrap
the SVG in a container with `overflow-x: auto`.

## Writing the output for the static site

Docs example for files:

```python
from pathlib import Path
svg = displacy.render(doc, style="dep", jupyter=False)
Path("public/img/sentence.svg").open("w", encoding="utf-8").write(svg)
```

Embedding in JSON for the front end (project pattern):

```python
record = {
    "id": review_id,
    "ent_html": displacy.render(doc, style="ent", options=options, jupyter=False, minify=True),
    "dep_svg": displacy.render(short_sent, style="dep", options={"compact": True}, jupyter=False),
}
```

- `page=True` wraps the markup "as a full HTML page"; use `page=False` (default) for fragments
  inserted into an existing page.
- The markup is inserted with `innerHTML`. It contains review text, so only use build-time
  output from your own script, never render text a visitor typed this way without escaping.
  (spaCy escapes the text in its templates; unverified for every edge case, so spot-check a
  review containing `<` or `&`.)
- Give each embedded dep SVG a unique wrapper; if the same page holds many SVGs, check that
  arrow marker ids do not collide (unverified; inspect the output).

## Rendering without a Doc: manual=True

```python
ex = {"text": "But Google is starting from behind.",
      "ents": [{"start": 4, "end": 10, "label": "ORG"}],
      "title": None}
html = displacy.render(ex, style="ent", manual=True, jupyter=False)
```

`start` and `end` are character offsets. `displacy.parse_ents(doc)` and
`displacy.parse_deps(doc)` produce these dict formats from a Doc.

This is the route for showing corrected or hand-labelled entities next to the model's output
on the evaluation page.

Docs advice for web apps: do not wrap and serve the displaCy renderer per request; do the
processing on the server and render client-side. A static site does the equivalent by
rendering once at build time.

## Sources

- https://spacy.io/usage/visualizers
- https://spacy.io/api/top-level (displacy.render, visualizer options)
