# Named entities in spaCy

## Reading entities

Docs example (linguistic features, Named Entity Recognition):

```python
import spacy
nlp = spacy.load("en_core_web_sm")
doc = nlp("Apple is looking at buying U.K. startup for $1 billion")
for ent in doc.ents:
    print(ent.text, ent.start_char, ent.end_char, ent.label_)
```

| Text | Start | End | Label | Description |
| --- | --- | --- | --- | --- |
| Apple | 0 | 5 | ORG | Companies, agencies, institutions. |
| U.K. | 27 | 31 | GPE | Geopolitical entity, i.e. countries, cities, states. |
| $1 billion | 44 | 54 | MONEY | Monetary values, including unit. |

- `doc.ents`: tuple of `Span` objects. Entities do not overlap.
- `ent.text`, `ent.label_` (string label), `ent.start_char` / `ent.end_char` (character offsets
  into `doc.text`, what a front end needs to highlight), `ent.start` / `ent.end` (token indices).
- `ent.label` without the underscore is an integer hash. Always use `label_` in output.

Token level (docs example "San Francisco considers banning sidewalk delivery robots"):

| Token | ent_iob_ | ent_type_ | Meaning |
| --- | --- | --- | --- |
| San | B | GPE | beginning of an entity |
| Francisco | I | GPE | inside an entity |
| considers | O | "" | outside an entity |

## The label set of en_core_web_sm (OntoNotes 5)

Descriptions are the exact strings in spaCy's `glossary.py`, which is what
`spacy.explain(label)` returns.

| Label | spacy.explain text | Likely in game reviews (observation) |
| --- | --- | --- |
| PERSON | People, including fictional | Characters (Mario, Kratos), reviewers' relatives |
| NORP | Nationalities or religious or political groups | "Japanese", "American" |
| FAC | Buildings, airports, highways, bridges, etc. | Rare |
| ORG | Companies, agencies, institutions, etc. | Nintendo, Sony, EA, Amazon |
| GPE | Countries, cities, states | Japan, US |
| LOC | Non-GPE locations, mountain ranges, bodies of water | Rare |
| PRODUCT | Objects, vehicles, foods, etc. (not services) | Consoles, controllers, sometimes game titles |
| EVENT | Named hurricanes, battles, wars, sports events, etc. | Christmas sales, tournaments |
| WORK_OF_ART | Titles of books, songs, etc. | Game titles often land here |
| LAW | Named documents made into laws. | Rare |
| LANGUAGE | Any named language | "English", "Spanish" |
| DATE | Absolute or relative dates or periods | "last year", "2 weeks" |
| TIME | Times smaller than a day | "40 hours" may be TIME or QUANTITY |
| PERCENT | Percentage, including "%" | "100%" |
| MONEY | Monetary values, including unit | "$60" |
| QUANTITY | Measurements, as of weight or distance | |
| ORDINAL | "first", "second", etc. | "first game", "second controller" |
| CARDINAL | Numerals that do not fall under another type | "two players", "10/10" |

## spacy.explain

API: "Get a description for a given POS tag, dependency label or entity type." Returns the
explanation, "or `None` if not found in the glossary". Custom ruler labels such as `GAME`
return `None`, so supply your own description for them.

```python
LABEL_HELP = {lab: spacy.explain(lab) for lab in nlp.get_pipe("ner").labels}
LABEL_HELP.update({"GAME": "Video game title (rule-based)", "PLATFORM": "Console or platform (rule-based)"})
```

Ship `LABEL_HELP` in the JSON so the site can show a tooltip per label.

## Output shape for the static site (project pattern)

```python
def ents_json(doc):
    return [{"text": e.text, "label": e.label_, "start": e.start_char, "end": e.end_char}
            for e in doc.ents]
```

Aggregating across reviews:

```python
from collections import Counter
KEEP = {"ORG", "PRODUCT", "WORK_OF_ART", "PERSON", "GPE", "GAME", "PLATFORM"}
counts = Counter((e.text.strip().lower(), e.label_) for d in docs for e in d.ents if e.label_ in KEEP)
```

Numeric labels (CARDINAL, ORDINAL, DATE, TIME, MONEY, PERCENT, QUANTITY) are correct but
dominate the counts. Filter them out of "top entities" charts and say so.

## Things to expect (observations, see nlp-evaluator/ner-error-types.md)

- The model is statistical and trained on OntoNotes, not on game text. Game titles get split
  between PRODUCT, WORK_OF_ART, ORG and PERSON, or missed.
- Lowercased names ("xbox", "mario kart") are missed more often than capitalised ones.
- Capitalised ordinary words at the start of sentences or in ALL CAPS ("GREAT GAME") can be
  tagged as entities.
- Normalise case and whitespace before counting, and fix the important names with the entity
  ruler instead of post-hoc string hacks.

## Sources

- https://spacy.io/usage/linguistic-features (Named Entity Recognition)
- https://spacy.io/models/en (ner label scheme)
- https://raw.githubusercontent.com/explosion/spaCy/master/spacy/glossary.py
- https://spacy.io/api/top-level (spacy.explain)
