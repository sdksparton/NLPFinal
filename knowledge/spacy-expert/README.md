# spacy-expert knowledge folder

Reference notes for the spaCy subagent of PixelPulse (Video Game Review Analyzer).
spaCy runs only at build time in Python (it is not a Pyodide package) and writes static JSON
and HTML for the site. Notes were taken from spacy.io usage and API pages, the spaCy source on
GitHub and the spacy-models release page on 2026-11-30. Each file ends with the URLs opened.

| File | What it covers |
| --- | --- |
| pipelines.md | spacy.load, the pipeline components, nlp.pipe with batch_size, disabling and excluding components |
| en_core_web_sm.md | Components, label scheme, reported accuracy, size, installing the wheel from requirements.txt |
| entities.md | doc.ents, ent.label_, the OntoNotes label set with meanings, spacy.explain |
| noun-chunks.md | doc.noun_chunks, chunk.root, root.head, use as aspect candidates |
| dependency-parse.md | token.dep_, token.head, children, amod / nsubj / acomp / neg, an aspect-opinion extraction pattern |
| entity-ruler.md | Adding entity_ruler before "ner", phrase and token patterns, LOWER, overwrite_ents, custom labels |
| lemmas.md | token.lemma_ and the rule-based lemmatizer in the sm pipeline |
| displacy.md | displacy.render with style ent and dep, options, HTML and SVG for a static page |

Conventions used in these notes:

- "Docs say" = read from the page listed under Sources.
- "Observation" or "project pattern" = written for this project, not a quote from the docs.
- "Unverified" = believed true but not confirmed from a page that was opened.
