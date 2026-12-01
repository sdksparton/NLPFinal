# NER evaluation and error types

## How spaCy scores NER

Scorer API: "The `Scorer` computes evaluation scores. It's typically created by
`Language.evaluate`." For entities it returns `ents_p`, `ents_r`, `ents_f` and `ents_per_type`.

`Scorer.score_spans` "Returns PRF scores for labeled or unlabeled spans." Relevant arguments:

| Argument | Docs description |
| --- | --- |
| `examples` | "The `Example` objects holding both the predictions and the correct gold-standard annotations." |
| `labeled` | "Defaults to `True`. If set to `False`, two spans will be considered equal if their start and end match, irrespective of their label." |
| `allow_overlap` | "Defaults to `False`. Whether or not to allow overlapping spans." |
| RETURNS | "the PRF scores under the keys `{attr}_p`, `{attr}_r`, `{attr}_f` and the per-type PRF scores under `{attr}_per_type`" |

`get_ner_prf`: "Compute micro-PRF and per-entity PRF scores."

What follows from the `labeled` description: with the default `labeled=True` a predicted
entity counts as correct only when its start, its end AND its label all match a gold entity.
There is no partial credit. One boundary mistake costs twice: the wrong span is a false
positive and the missed gold span is a false negative.

    precision = correct predicted entities / all predicted entities
    recall    = correct predicted entities / all gold entities
    F         = 2 * P * R / (P + R)

"Micro" means the counts are pooled over all entity types before dividing, so frequent types
dominate. `ents_per_type` gives the breakdown.

Published figure for `en_core_web_sm` 3.8.0 (release page): ENTS_P 84.30, ENTS_R 84.36,
ENTS_F 84.33, on Explosion's evaluation data. Not a figure for game reviews.

## What PixelPulse can and cannot claim

The sampled reviews have no gold entity annotations, so `Scorer` cannot be run on them as is.
Options, in order of effort:

1. Manual audit (minimum). Take a fixed random sample of entity predictions (for example 100),
   mark each correct or assign an error type from the table below. This gives a
   **precision estimate** and an error breakdown. It does not give recall.
2. Small gold set. Hand-annotate all entities in 30 to 50 reviews, then compute exact-match
   P / R / F per label. This gives recall too. State the size of the set.
3. Report the model's published score as context, clearly labelled as not ours.

Gold set to `Scorer` (only if option 2 is done; `Example` usage is standard spaCy training
API, check the call on the installed version):

```python
from spacy.training import Example
from spacy.scorer import Scorer

examples = []
for text, gold_spans in gold:                      # gold_spans: [(start_char, end_char, label)]
    pred = nlp(text)
    ref = nlp.make_doc(text)
    ref.ents = [ref.char_span(s, e, label=l) for s, e, l in gold_spans]
    examples.append(Example(pred, ref))
scores = Scorer.score_spans(examples, "ents")      # ents_p, ents_r, ents_f, ents_per_type
```

`char_span` returns `None` when offsets do not fall on token boundaries; check for that.

## Error categories for the manual audit

The categories are our taxonomy for this project (observations). The scoring consequences come
from the exact-match rule above.

| Type | What it looks like | Example in game reviews | Effect on exact-match score |
| --- | --- | --- | --- |
| Boundary error | Right entity, wrong span: too short or too long | "Mario" from "Super Mario Odyssey"; "the Nintendo Switch" including "the" | 1 FP + 1 FN |
| Wrong label | Span right, type wrong | "Zelda" as PERSON or ORG when a game title is meant; "Switch" as ORG | 1 FP + 1 FN (correct if `labeled=False`) |
| False positive on capitalised word | A non-entity is tagged | "GREAT", "Love", "Awesome Game" at sentence start or in ALL CAPS | 1 FP |
| Missed entity (false negative) | A real name is not tagged | lowercase "xbox", "ps5", "mario kart"; unusual titles | 1 FN |
| Split or merged entity | One name becomes two spans, or two names one | "Call of Duty" + "Modern Warfare" split; "Sony PlayStation" merged | FP(s) + FN(s) |
| Numeric clutter | Correct but uninteresting | "one", "first", "2", "10/10" as CARDINAL / ORDINAL | Correct, but hides useful entities in charts |
| Label not in the scheme | The thing has no fitting label | game titles and platforms have no dedicated OntoNotes label | Depends on the guideline chosen |

Why these are expected (reasoning, to be confirmed on the sample):

- The model was trained on OntoNotes 5 (news, web, conversation). Game titles, studios and
  hardware are under-represented and its label set has no GAME or PLATFORM.
  WORK_OF_ART is defined as "Titles of books, songs, etc." and PRODUCT as "Objects, vehicles,
  foods, etc. (not services)", so a game can reasonably be either.
- Statistical NER leans on capitalisation and context. Reviews use all-caps emphasis, lowercase
  product names and missing punctuation.
- The small model has no word vectors (0 keys), so it has less lexical knowledge than md / lg.

## Annotation guideline to fix before auditing

Decide and write down, otherwise the audit is not repeatable:

- Game titles: which label counts as correct (with the entity ruler: `GAME`).
- Platforms and consoles: `PLATFORM` via the ruler, or `PRODUCT` from the model.
- Whether determiners and possessives belong to the span ("the Switch", "Nintendo's").
- Whether numeric entities are audited or excluded.

## Reporting

- Give counts, not only percentages: "71 of 100 audited predictions correct".
- Separate model entities from entity-ruler entities. Ruler matches are near-certain by
  construction and would inflate the model's numbers.
- Show before and after the ruler on the same audited sample; that is the clearest evidence
  that the custom patterns helped.
- Keep the audited sample ids and labels in the repo (a small JSON) so the numbers can be
  re-derived.

## Sources

- https://spacy.io/api/scorer
- https://spacy.io/api/entityruler (scorer default get_ner_prf)
- https://spacy.io/models/en
- https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0
- https://raw.githubusercontent.com/explosion/spaCy/master/spacy/glossary.py (label definitions)
