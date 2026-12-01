# spaCy pipelines

## Loading

```python
import spacy
nlp = spacy.load("en_core_web_sm")           # load an installed package by name
nlp = spacy.load("/path/to/en_core_web_sm")  # or from a directory
doc = nlp("This is a sentence.")
```

Alternative import form (docs): `import en_core_web_sm; nlp = en_core_web_sm.load()`.

`spacy.load(name, *, vocab=True, disable=..., enable=..., exclude=..., config=...)`:

| Argument | Docs description |
| --- | --- |
| `disable` | "Disabled pipes will be loaded but they won't be run unless you explicitly enable them by calling nlp.enable_pipe." |
| `enable` (v3.4) | "All other pipes will be disabled." |
| `exclude` (v3.0) | "Excluded components won't be loaded." |
| `config` | Optional config overrides. |

Load the model ONCE at module level. Loading inside a loop is the most common slowdown.

## Components in en_core_web_sm

Default pipeline order (release page): `tok2vec`, `tagger`, `parser`, `attribute_ruler`,
`lemmatizer`, `ner`. A `senter` component is also shipped but is not in the default pipeline.

| Component | What it sets (observation, standard spaCy behaviour) |
| --- | --- |
| tokenizer | Always runs first; not listed in `nlp.pipe_names`. |
| tok2vec | Shared token vectors used by the components after it. |
| tagger | `token.tag_` (fine-grained POS). |
| parser | `token.dep_`, `token.head`, `doc.sents`, `doc.noun_chunks`. |
| attribute_ruler | Maps tags to `token.pos_` and handles exceptions. |
| lemmatizer | `token.lemma_` (rule mode, needs POS). |
| ner | `doc.ents`, `token.ent_type_`, `token.ent_iob_`. |

Inspecting (docs table):

| Attribute | Meaning |
| --- | --- |
| `nlp.pipeline` | `(name, component)` tuples of the processing pipeline, in order. |
| `nlp.pipe_names` | Pipeline component names, in order. |
| `nlp.component_names` | All component names, including disabled components. |
| `nlp.disabled` | Names of components that are currently disabled. |

## Processing many texts: nlp.pipe

Docs: replace `docs = [nlp(text) for text in texts]` with `docs = list(nlp.pipe(texts))`.

`Language.pipe(texts, *, as_tuples=False, batch_size=None, disable=[], component_cfg=None, n_process=1)`

- `batch_size`: "The number of texts to buffer." Default is `nlp.batch_size` ("typically 1000").
- `as_tuples=True`: input is `(text, context)` tuples, output is `(doc, context)` tuples.
  This is how a review id travels with its text.
- `n_process`: "Number of processors to use. Defaults to 1."
- Yields "Documents in the order of the original text."

```python
pairs = [(r["text"], {"id": r["id"], "rating": r["rating"]}) for r in reviews]
for doc, ctx in nlp.pipe(pairs, as_tuples=True, batch_size=64):
    out.append({"id": ctx["id"], "ents": [(e.text, e.label_) for e in doc.ents]})
```

Multiprocessing (docs): `nlp.pipe(texts, n_process=4)`, or `n_process=-1` for all CPUs
("use with caution!"). The docs warn that the `spawn` start method (macOS and Windows) "can be
slow for larger models because the model data is copied in memory for each new process", and
that for shorter tasks "it can be faster to use a smaller number of processes with a larger
batch size".

Observation for PixelPulse: about 300 short reviews finish in seconds with `n_process=1`.
Keep it single-process; multiprocessing adds startup cost and complicates Windows runs.

## Disabling and excluding components

Docs: disabling "can sometimes make a big difference and improve loading and inference speed".

```python
nlp = spacy.load("en_core_web_sm", exclude=["ner"])                 # never loaded
nlp = spacy.load("en_core_web_sm", disable=["tagger", "parser"])    # loaded, not run
nlp.enable_pipe("tagger")

# only for this pass
for doc in nlp.pipe(texts, disable=["tagger", "parser", "lemmatizer"]):
    ...

# temporarily, restored at the end of the block
with nlp.select_pipes(disable=["tagger", "parser", "lemmatizer"]):
    doc = nlp("I won't be tagged and parsed")
with nlp.select_pipes(enable="parser"):
    doc = nlp("I will only be parsed")
```

The docs' NER-only example for this model:
`nlp.pipe(texts, disable=["tok2vec", "tagger", "parser", "attribute_ruler", "lemmatizer"])`.

Dependencies to respect (observation): `lemmatizer` in rule mode needs POS from
`tagger` + `attribute_ruler`; `doc.noun_chunks` and `doc.sents` need `parser`. PixelPulse
uses entities, noun chunks, the parse and lemmas, so run the full pipeline in one pass rather
than several partial passes.

Other edits: `nlp.remove_pipe("parser")`, `nlp.rename_pipe("ner", "entityrecognizer")`,
`nlp.replace_pipe("tagger", "my_custom_tagger")`.

## Adding components

`nlp.add_pipe(factory_name, name=None, *, before=None, after=None, first=None, last=None, config={}, ...)`

"Only one of before, after, first or last can be set. Default behavior is last=True."
Example: `ruler = nlp.add_pipe("entity_ruler", before="ner")` (see entity-ruler.md).

## Sources

- https://spacy.io/usage/processing-pipelines
- https://spacy.io/api/language
- https://spacy.io/api/top-level
- https://spacy.io/usage/models
- https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0
