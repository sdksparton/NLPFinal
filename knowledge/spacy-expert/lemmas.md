# Lemmas

## What you get

API (Lemmatizer, Assigned Attributes):

| Location | Value |
| --- | --- |
| `Token.lemma` | The lemma (hash). int |
| `Token.lemma_` | The lemma. str |

Always use `lemma_` (with the underscore) for output.

## The lemmatizer in en_core_web_sm is rule-based

Docs example (linguistic features, Lemmatization):

```python
import spacy

# English pipelines include a rule-based lemmatizer
nlp = spacy.load("en_core_web_sm")
lemmatizer = nlp.get_pipe("lemmatizer")
print(lemmatizer.mode)  # 'rule'

doc = nlp("I was reading the paper.")
print([token.lemma_ for token in doc])
# ['I', 'be', 'read', 'the', 'paper', '.']
```

API description: "Component for assigning base forms to tokens using rules based on
part-of-speech tags, or lookup tables."

- Modes: `"lookup"` (a table from word form to lemma, no POS needed) and `"rule"` (rules that
  depend on the part of speech). "Defaults to `lookup` if no language-specific lemmatizer is
  available"; English specifies `rule`.
- "The lemmatizer modes `rule` and `pos_lookup` require `token.pos` from a previous pipeline
  component". In en_core_web_sm that is `tagger` followed by `attribute_ruler`.
- `overwrite`: "Whether to overwrite existing lemmas. Defaults to `False`."
- Tables used by the modes are named `lemma_lookup`, `lemma_rules`, `lemma_exc`, `lemma_index`
  (the default data comes from the `spacy-lookups-data` package; the trained English pipelines
  ship their own tables).

Consequence (observation): if `tagger` or `attribute_ruler` is disabled, the rule lemmatizer
has no POS to work with and lemmas degrade or a warning is raised. Do not disable them when
lemmas are needed. Pipeline order is tok2vec, tagger, parser, attribute_ruler, lemmatizer, ner.

## Because it depends on POS, the same string can lemmatize differently

- "meeting" as a verb -> "meet"; as a noun -> "meeting".
- "left" as a verb -> "leave"; as an adjective -> "left".

So a POS tagging error produces a lemma error. Reviews with typos and no punctuation are
harder to tag than edited text.

## Use in PixelPulse (project pattern)

Lemmas merge inflected forms before counting: "graphics" stays "graphic(s)", "played",
"playing", "plays" -> "play", "controllers" -> "controller".

```python
def lemma_tokens(doc):
    return [t.lemma_.lower() for t in doc
            if t.is_alpha and not t.is_stop and len(t) > 2]
```

- `t.is_stop` uses spaCy's own English stop list, which is NOT the same list as NLTK's
  stopwords corpus. Pick one list per chart and name it on the method page. If NLTK and spaCy
  counts are shown side by side, apply the same stop list to both.
- Lowercase the lemma yourself. Rule lemmas keep the case of proper nouns, and the docs
  example shows the pronoun lemma 'I'.
- Use `lemma_` for aspect grouping (`chunk.root.lemma_`) and for opinion adjectives
  ("better", "best" may or may not reduce to "good"; check before promising it).

Comparison with NLTK (observation): NLTK's `FreqDist` over `word_tokenize` output counts
surface forms. A side-by-side "raw tokens (NLTK) against lemmas (spaCy)" table is a clear way
to show what lemmatization does on this data set.

## Quick checks to run on the sample

```python
doc = nlp("The controllers were breaking and my kids played it constantly.")
print([(t.text, t.pos_, t.lemma_) for t in doc])
```

Look at 20 lemmas from real reviews before using them in a chart. Expect problems with:

- Game slang and names not in the tables ("respawned", "nerfed", "DLCs"): the lemma is usually
  the lowercased form or a partly stripped form.
- Words in ALL CAPS and misspellings.
- Plural-looking product names ("Sims", "Pokemon Scarlet").

## Sources

- https://spacy.io/usage/linguistic-features (Lemmatization)
- https://spacy.io/api/lemmatizer
- https://spacy.io/models/en (component list and order)
