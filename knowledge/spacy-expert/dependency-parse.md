# Dependency parse

## Vocabulary

Docs (Navigating the parse tree): "spaCy uses the terms **head** and **child** to describe the
words connected by a single arc in the dependency tree. The term **dep** is used for the arc
label, which describes the type of syntactic relation that connects the child to the head. As
with other attributes, the value of `.dep` is a hash value. You can get the string value with
`.dep_`."

| Attribute | Meaning |
| --- | --- |
| `token.dep_` | Label of the arc from this token to its head |
| `token.head` | The parent token. The root of a sentence is its own head and has `dep_ == "ROOT"` |
| `token.children` | "a sequence of Token objects", the direct dependents |
| `token.lefts`, `token.rights` | "syntactic children that occur before and after the token", in sentence order |
| `token.n_lefts`, `token.n_rights` | Counts of left and right children |
| `token.subtree` | The token and everything below it, "an ordered sequence of tokens" |
| `token.ancestors` | Walk up the tree; `token.is_ancestor(other)` checks dominance |

Docs example (find verbs that have a subject, working from the subject upward):

```python
from spacy.symbols import nsubj, VERB
verbs = set()
for possible_subject in doc:
    if possible_subject.dep == nsubj and possible_subject.head.pos == VERB:
        verbs.add(possible_subject.head)
```

## Labels used in this project

Exact glossary text (`spacy.explain`), en_core_web_sm scheme:

| Label | spacy.explain | Review example (observation) |
| --- | --- | --- |
| `amod` | adjectival modifier | "**great** graphics": great -amod-> graphics |
| `nsubj` | nominal subject | "the **story** is boring": story -nsubj-> is |
| `acomp` | adjectival complement | "the story is **boring**": boring -acomp-> is |
| `attr` | attribute | "this is a **masterpiece**": masterpiece -attr-> is |
| `neg` | negation modifier | "is **not** fun": not -neg-> is |
| `advmod` | adverbial modifier | "**really** fun": really -advmod-> fun |
| `dobj` | direct object | "I love the **combat**": combat -dobj-> love |
| `compound` | compound | "**frame** rate": frame -compound-> rate |
| `conj` | conjunct | "fun and **addictive**": addictive -conj-> fun |
| `prep` / `pobj` | prepositional modifier / object of preposition | "problems with the **camera**" |
| `xcomp`, `ccomp` | open clausal / clausal complement | "seems to be broken" |
| `ROOT` | root | main verb of the sentence |

Note the copular structure in this scheme: in "The graphics are great", the verb "are" is the
ROOT, "graphics" is its `nsubj` and "great" is its `acomp`. The adjective does not attach
directly to the noun.

## Aspect-opinion pair extraction (project pattern, not from the docs)

Two patterns cover most review sentences.

1. Attributive: ADJ -amod-> NOUN ("great graphics").
2. Predicative: NOUN -nsubj-> VERB <-acomp- ADJ ("the graphics are great").

```python
def aspect_term(noun):
    parts = [c.text for c in noun.lefts if c.dep_ == "compound"] + [noun.text]
    return " ".join(parts).lower()

def is_negated(tok):
    """True if the token or its governing verb has a neg child."""
    if any(c.dep_ == "neg" for c in tok.children):
        return True
    return tok.dep_ in {"acomp", "attr"} and any(c.dep_ == "neg" for c in tok.head.children)

def with_conjuncts(adj):
    yield adj
    for c in adj.children:                      # "fun and addictive"
        if c.dep_ == "conj" and c.pos_ == "ADJ":
            yield c

def aspect_opinion_pairs(doc):
    pairs = []
    for tok in doc:
        # Pattern 1: adjective modifying a noun
        if tok.dep_ == "amod" and tok.pos_ == "ADJ" and tok.head.pos_ in {"NOUN", "PROPN"}:
            for adj in with_conjuncts(tok):
                pairs.append({"aspect": aspect_term(tok.head), "opinion": adj.lemma_.lower(),
                              "negated": is_negated(adj), "pattern": "amod"})
        # Pattern 2: noun subject + linking verb + adjective complement
        if tok.dep_ == "acomp" and tok.pos_ == "ADJ":
            subjects = [c for c in tok.head.children
                        if c.dep_ == "nsubj" and c.pos_ in {"NOUN", "PROPN"}]
            for subj in subjects:
                for adj in with_conjuncts(tok):
                    pairs.append({"aspect": aspect_term(subj), "opinion": adj.lemma_.lower(),
                                  "negated": is_negated(tok), "pattern": "acomp"})
    return pairs
```

Expected behaviour:

- "Great graphics but the controls are not responsive."
  -> (graphics, great, negated False, amod), (controls, responsive, negated True, acomp)
- "The story is boring and predictable." -> (story, boring), (story, predictable)

Run it per sentence (`for sent in doc.sents`) if sentence text is wanted next to each pair.

## Limits of the pattern (observations)

- Pronoun subjects are skipped ("It is great" has no noun aspect). That is intended; resolving
  "it" needs coreference, which the sm pipeline does not do.
- Negation is only detected as a direct `neg` child of the adjective or of its verb.
  "I don't think the story is good" is not caught.
- Opinions expressed with verbs or nouns ("I love the combat", "the camera is a nightmare")
  need extra patterns (`dobj` of an opinion verb; `attr`).
- Not every adjective is an opinion ("first level", "new console"). Either filter with a
  sentiment lexicon (for example keep adjectives VADER scores as non-zero) or show them as is
  and label the chart "adjectives describing each aspect".
- Parser accuracy is about 90 LAS on its own test data and lower on informal reviews, so some
  pairs will be wrong. Publish a count and a few examples, not a claim of accuracy.

Inspect a parse while debugging:

```python
for t in doc:
    print(f"{t.text:12} {t.dep_:10} {t.head.text:12} {t.pos_:6} {[c.text for c in t.children]}")
```

## Sources

- https://spacy.io/usage/linguistic-features (Navigating the parse tree, Noun chunks)
- https://spacy.io/models/en (parser label scheme)
- https://raw.githubusercontent.com/explosion/spaCy/master/spacy/glossary.py
- https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0 (DEP_LAS)
