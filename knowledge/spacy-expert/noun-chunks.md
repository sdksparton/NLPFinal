# Noun chunks

## Definition

Docs (linguistic features, Noun chunks): "Noun chunks are 'base noun phrases' - flat phrases
that have a noun as their head. You can think of noun chunks as a noun plus the words
describing the noun - for example, 'the lavish green grass' or 'the world's largest tech
fund'. To get the noun chunks in a document, simply iterate over `Doc.noun_chunks`."

## Docs example

```python
import spacy
nlp = spacy.load("en_core_web_sm")
doc = nlp("Autonomous cars shift insurance liability toward manufacturers")
for chunk in doc.noun_chunks:
    print(chunk.text, chunk.root.text, chunk.root.dep_, chunk.root.head.text)
```

| Text | root.text | root.dep_ | root.head.text |
| --- | --- | --- | --- |
| Autonomous cars | cars | nsubj | shift |
| insurance liability | liability | dobj | shift |
| manufacturers | manufacturers | pobj | toward |

## The attributes

- `chunk` is a `Span`: `chunk.text`, `chunk.start_char`, `chunk.end_char`, iteration over tokens.
- `chunk.root`: the head noun of the phrase, the token that connects the chunk to the rest of
  the sentence ("cars" in "Autonomous cars").
- `chunk.root.dep_`: the relation of that noun to its head (`nsubj` subject, `dobj` direct
  object, `pobj` object of a preposition).
- `chunk.root.head`: the token the chunk attaches to (the verb "shift", the preposition
  "toward").

Requirements (observation): noun chunks are computed from the dependency parse and POS tags,
so `parser` and `tagger` must be enabled. With the parser disabled, iterating
`doc.noun_chunks` raises an error.

Noun chunks are flat and do not nest or overlap. A prepositional phrase is a separate chunk:
"the graphics of this game" gives "the graphics" and "this game".

## Using noun chunks as aspect candidates (project pattern)

In reviews the things people have opinions about are mostly noun phrases: "the graphics",
"the story", "battery life", "the controls". Count chunk roots by lemma to get an aspect list.

```python
from collections import Counter

PRONOUN_POS = {"PRON"}
aspects = Counter()
for doc in docs:
    for chunk in doc.noun_chunks:
        root = chunk.root
        if root.pos_ in PRONOUN_POS or root.is_stop or not root.is_alpha:
            continue                      # skip "it", "I", "this", numbers
        aspects[root.lemma_.lower()] += 1

top_aspects = aspects.most_common(20)
```

Cleaning a chunk for display (drop the leading determiner and possessives):

```python
def clean_chunk(chunk):
    toks = [t for t in chunk if t.dep_ not in {"det", "poss"} and not t.is_punct]
    return " ".join(t.text.lower() for t in toks)

# "the lavish green grass" -> "lavish green grass"
```

Linking a chunk to an opinion word uses `chunk.root.head` and the modifiers inside the chunk.
The adjectives inside a chunk are its `amod` children:

```python
for chunk in doc.noun_chunks:
    adjs = [t.text for t in chunk.root.children if t.dep_ == "amod"]
    # "great graphics" -> root "graphics", adjs ["great"]
```

The full pattern, including "the graphics are great" (`acomp`) and negation, is in
dependency-parse.md.

## Pitfalls (observations)

- Pronouns are noun chunks. "It", "I", "you", "this" will top the counts unless filtered.
- "game" is the most frequent chunk root in game reviews. Either drop it from the aspect chart
  or keep it and say so; it is the product, not an aspect.
- Chunk boundaries depend on the parse. Typos and missing punctuation in reviews produce odd
  chunks. Spot-check 20 before publishing a chart.
- Counting `chunk.text` gives many near-duplicates ("the graphics", "graphics", "The
  graphics"). Count `chunk.root.lemma_.lower()` instead.
- Compound nouns: the root of "battery life" is "life". To keep the whole term, join the
  `compound` children with the root:

```python
def aspect_term(root):
    parts = [c.text for c in root.lefts if c.dep_ == "compound"] + [root.text]
    return " ".join(parts).lower()        # "battery life", "frame rate"
```

## Sources

- https://spacy.io/usage/linguistic-features (Noun chunks, Navigating the parse tree)
- https://spacy.io/models/en (parser label scheme)
- https://raw.githubusercontent.com/explosion/spaCy/master/spacy/glossary.py (label meanings)
