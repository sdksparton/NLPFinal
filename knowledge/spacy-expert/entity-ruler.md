# Entity ruler

Docs: "The entity ruler lets you add spans to the `Doc.ents` using token-based rules or exact
phrase matches. It can be combined with the statistical `EntityRecognizer` to boost accuracy,
or used on its own to implement a purely rule-based entity recognition system."

## Pattern types

"Entity patterns are dictionaries with two keys: `"label"`, specifying the label to assign to
the entity if the pattern is matched, and `"pattern"`, the match pattern."

1. Phrase pattern, a string, "for exact string matches":

```python
{"label": "ORG", "pattern": "Apple"}
```

2. Token pattern, a list "with one dictionary describing one token":

```python
{"label": "GPE", "pattern": [{"LOWER": "san"}, {"LOWER": "francisco"}]}
```

- A phrase pattern is exact and case-sensitive by default: "Apple" does not match "apple".
- `{"LOWER": "san"}` compares the lowercased token text, so it matches "San", "SAN", "san".
- Token patterns follow spaCy's tokenization. "PS5" is one token; "Xbox One" is two; a title
  with a colon or hyphen splits into more. Check with `[t.text for t in nlp.make_doc(title)]`.

## Adding it before "ner"

```python
import spacy
nlp = spacy.load("en_core_web_sm")
ruler = nlp.add_pipe("entity_ruler", before="ner")
ruler.add_patterns([
    {"label": "PLATFORM", "pattern": [{"LOWER": "nintendo"}, {"LOWER": "switch"}]},
    {"label": "PLATFORM", "pattern": [{"LOWER": {"IN": ["ps4", "ps5", "xbox", "playstation"]}}]},
    {"label": "GAME", "pattern": [{"LOWER": "mario"}, {"LOWER": "kart"}]},
])
```

Docs on position: "If it's added **before the "ner" component**, the entity recognizer will
respect the existing entity spans and adjust its predictions around it. This can significantly
improve accuracy in some cases. If it's added **after the "ner" component**, the entity ruler
will only add spans to the `doc.ents` if they don't overlap with existing entities predicted
by the model. To overwrite overlapping entities, you can set `overwrite_ents=True` on
initialization."

| Placement | Who wins on overlap |
| --- | --- |
| `before="ner"` | The ruler. NER predicts around the ruler's spans. Use this for PixelPulse. |
| after ner (default `last=True`) | The model, unless `config={"overwrite_ents": True}` |

`nlp.add_pipe` accepts only one of `before`, `after`, `first`, `last`; the default is last.

Overlap between two ruler matches: "the pattern matching most tokens takes priority. If they
also happen to be equally long, then the match occurring first in the `Doc` is chosen."

## Config (API table)

| Setting | Default | Meaning |
| --- | --- | --- |
| `phrase_matcher_attr` | `None` | Attribute for the internal PhraseMatcher, "e.g. `LOWER` to match on the lowercase token text" |
| `overwrite_ents` | `False` | "If existing entities are present, e.g. entities added by the model, overwrite them by matches if necessary." |
| `validate` | `False` | Validate patterns against the schema |
| `ent_id_sep` | `"\|\|"` | Separator used internally for entity IDs |

Case-insensitive phrase patterns for a long list of titles:

```python
ruler = nlp.add_pipe("entity_ruler", before="ner", config={"phrase_matcher_attr": "LOWER"})
ruler.add_patterns([{"label": "GAME", "pattern": title} for title in GAME_TITLES])
```

`phrase_matcher_attr` affects only string (phrase) patterns. Token patterns state their own
attribute per token.

## Custom labels

The label is any string; it becomes `ent.label_`. `GAME`, `PLATFORM`, `GENRE`, `STUDIO` are all
fine and appear in `doc.ents` beside the model's labels. Remember:

- `spacy.explain("GAME")` returns `None`; write your own description (entities.md).
- displaCy has no preset colour for a custom label; pass one in `options["colors"]`
  (displacy.md).

## IDs: several surface forms, one entity

```python
patterns = [
    {"label": "PLATFORM", "pattern": [{"LOWER": "ps5"}], "id": "playstation-5"},
    {"label": "PLATFORM", "pattern": [{"LOWER": "playstation"}, {"LOWER": "5"}], "id": "playstation-5"},
]
# ent.ent_id_ == "playstation-5" for both, so counts can be merged on ent_id_
```

Docs: "the `ent_id_` property of the matched entity is set to the `id` given in the patterns."

## Pattern files

```python
ruler.to_disk("./patterns.jsonl")                                   # one JSON object per line
ruler = nlp.add_pipe("entity_ruler", before="ner").from_disk("./patterns.jsonl")
```

Keeping patterns in `patterns.jsonl` in the repo makes the rule set reviewable and lets the
site link to it as part of the method.

## Notes (observations)

- An entity ruler with no patterns warns (W036) when it runs. Add patterns before processing.
- Build the pattern list from the data: take the most frequent product titles and platform
  names seen in the sample, not a guessed list.
- Common words as titles ("Destiny", "Control", "Prey", "Among Us") cause false positives when
  matched with LOWER. For those, use an exact-case phrase pattern or leave them out.
- Report ruler entities separately from model entities in the evaluation (which label came
  from rules), so the NER numbers are honest.

## Sources

- https://spacy.io/usage/rule-based-matching (Rule-based entity recognition)
- https://spacy.io/api/entityruler
- https://spacy.io/api/language (add_pipe)
