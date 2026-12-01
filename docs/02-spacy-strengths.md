# 02 - What spaCy does best for PixelPulse

spaCy runs one trained pipeline over the text and returns a `Doc` where every token already has
a part of speech, a lemma, a grammar link and (where relevant) an entity label. NLTK gives
counts; spaCy gives structure. PixelPulse uses spaCy for: named things, noun phrases, lemmas and
aspect-opinion pairs.

## The model: `en_core_web_sm`

Facts from the spaCy models page:

| Item | Value |
| --- | --- |
| Latest version | 3.8.0 |
| Size | 12 MB |
| Pipeline | `tok2vec`, `tagger`, `parser`, `attribute_ruler`, `lemmatizer`, `ner` |
| Training sources | OntoNotes 5, ClearNLP dependency conversion, WordNet 3.0 |
| Licence | MIT |
| Reported accuracy | tagging 0.97, parser UAS 0.92 / LAS 0.90, NER F-score 0.84, sentence F 0.91 |

Install (line format from the spaCy docs, with the current version put in):

```text
spacy==3.8.18
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```

The docs example uses version 3.7.1 in that URL. The 3.8.0 URL follows the same pattern but was
not opened during this research; check it once before the first deploy.

```python
import spacy
nlp = spacy.load("en_core_web_sm")
doc = nlp("The battery life is terrible but Zelda looks great on the Nintendo Switch.")
```

## Named entities

```python
for ent in doc.ents:
    print(ent.text, ent.start_char, ent.end_char, ent.label_)
```

The 18 labels in `en_core_web_sm`:
`CARDINAL`, `DATE`, `EVENT`, `FAC`, `GPE`, `LANGUAGE`, `LAW`, `LOC`, `MONEY`, `NORP`, `ORDINAL`,
`ORG`, `PERCENT`, `PERSON`, `PRODUCT`, `QUANTITY`, `TIME`, `WORK_OF_ART`

Panel mapping: people = `PERSON`; places = `GPE`, `LOC`, `FAC`; brands = `ORG`; products =
`PRODUCT`. `spacy.explain("GPE")` prints a short definition of a label.

## EntityRuler for consoles, brands and game titles

The model was trained on news-style text (OntoNotes), so it has no "console" label and often
misses game names. The EntityRuler adds exact rules on top.

```python
ruler = nlp.add_pipe("entity_ruler", before="ner")
ruler.add_patterns([
    {"label": "CONSOLE", "pattern": [{"LOWER": "nintendo"}, {"LOWER": "switch"}]},
    {"label": "CONSOLE", "pattern": [{"LOWER": {"IN": ["ps4", "ps5", "xbox", "wii"]}}]},
    {"label": "BRAND",   "pattern": [{"LOWER": {"IN": ["sony", "nintendo", "microsoft", "logitech"]}}]},
    {"label": "GAME",    "pattern": "Mario Kart", "id": "mario-kart"},
])
```

- A pattern is a string (exact phrase match) or a list of token dictionaries.
- Added **before** `ner`, "the entity recognizer will respect the existing entity spans and
  adjust its predictions around it". This is the setup PixelPulse uses.
- Added **after** `ner`, it only adds spans that do not overlap, unless `overwrite_ents=True`.
- Patterns can be saved and loaded as JSONL: `ruler.to_disk("./patterns.jsonl")`. Keep them in
  one file so the report can show which names are rule-based.

## Noun chunks

The docs define noun chunks as "base noun phrases - flat phrases that have a noun as their head".

```python
for chunk in doc.noun_chunks:
    print(chunk.text, chunk.root.text, chunk.root.dep_, chunk.root.head.text)
```

## Lemmas

English pipelines use a rule-based lemmatizer (`nlp.get_pipe("lemmatizer").mode` is `'rule'`).
`token.lemma_` turns "controllers" into "controller", so both count as one aspect.

## Dependency parse for aspect-opinion pairs

Each token has a `head` and a relation label `dep_`. Two patterns cover most review sentences
(all labels used are in the model's parser label list).

| Pattern | Example | Rule |
| --- | --- | --- |
| `amod` | "terrible battery life" | adjective with `dep_ == "amod"`; aspect is its head noun |
| `nsubj` + `acomp` | "The battery life is terrible" | adjective with `dep_ == "acomp"`; aspect is the `nsubj` child of the same verb |

```python
def aspect_opinions(doc):
    pairs = []
    for tok in doc:
        if tok.dep_ == "amod" and tok.head.pos_ in ("NOUN", "PROPN"):
            pairs.append((full_aspect(tok.head), tok.lemma_, negated(tok)))
        elif tok.dep_ == "acomp":
            for subj in (c for c in tok.head.children if c.dep_ == "nsubj"):
                pairs.append((full_aspect(subj), tok.lemma_, negated(tok.head)))
    return pairs

def full_aspect(noun):      # "battery" + "life"
    parts = [c.text for c in noun.lefts if c.dep_ == "compound"] + [noun.text]
    return " ".join(parts).lower()

def negated(tok):           # "is not good"
    return any(c.dep_ == "neg" for c in tok.children)
```

Worth adding: follow `conj` so "fast and smooth" gives two opinions; skip pronoun subjects.

## displaCy

`displacy.render` "returns a string containing the markup", so it can run at build time and the
HTML or SVG is saved into the JSON. `displacy.serve` starts a web server and is not used.

```python
from spacy import displacy
html = displacy.render(doc, style="ent", options={"colors": {"CONSOLE": "#7dd3fc", "GAME": "#fca5a5"}})
svg  = displacy.render(doc, style="dep", minify=True)
```

## Known error types of the small model

Stated by spaCy: models "are statistical and strongly depend on the examples they were trained
on". NER F-score is 0.84 on its own test data, which is news-style text, not reviews.

Expected on review text (to be confirmed on the sample; these are not quotes from the docs):

- Game titles missed or labelled `ORG`, `PERSON` or `PRODUCT` ("Zelda" as a person).
- Lowercase or misspelled names missed ("playstation", "nintedo"). The EntityRuler patterns use
  `LOWER` to fix the common ones.
- Parser errors on fragments, run-on sentences and ALL CAPS, which break the aspect rules.

Plan: hand-check 30 reviews, count wrong entities and wrong pairs, and report the numbers.

## Sources

- https://spacy.io/models/en
- https://spacy.io/usage/models
- https://spacy.io/usage/linguistic-features
- https://spacy.io/usage/rule-based-matching
- https://spacy.io/usage/visualizers
- https://pypi.org/project/spacy/
