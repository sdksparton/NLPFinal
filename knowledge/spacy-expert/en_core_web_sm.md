# en_core_web_sm

"English pipeline optimized for CPU. Components: tok2vec, tagger, parser, senter, ner,
attribute_ruler, lemmatizer." (spacy.io/models/en)

Naming: `en` language, `core` general-purpose pipeline, `web` trained on web text, `sm` small.

## Facts for version 3.8.0 (release page, checked 2026-11-30)

| Field | Value |
| --- | --- |
| Name | `en_core_web_sm` |
| Version | `3.8.0` |
| Requires spaCy | `>=3.8.0,<3.9.0` |
| Default pipeline | `tok2vec`, `tagger`, `parser`, `attribute_ruler`, `lemmatizer`, `ner` |
| Components | `tok2vec`, `tagger`, `parser`, `senter`, `attribute_ruler`, `lemmatizer`, `ner` |
| Vectors | 0 keys, 0 unique vectors (0 dimensions) |
| Sources | OntoNotes 5; ClearNLP Constituent-to-Dependency Conversion; WordNet 3.0 |
| License | MIT |
| Author | Explosion |
| Size | 12 MB on the model page; wheel asset listed as 12.2 MB |

"0 vectors" matters: the sm model has no real word vectors, so do not build features on
`token.vector` or `doc.similarity` with it (observation).

## Reported accuracy (release page, exact values)

| Metric | Score | Meaning |
| --- | --- | --- |
| TOKEN_ACC | 99.86 | Tokenization accuracy |
| TOKEN_P / R / F | 99.57 / 99.58 / 99.57 | Tokenization precision, recall, F |
| TAG_ACC | 97.29 | Fine-grained POS tag accuracy |
| SENTS_P / R / F | 92.01 / 89.39 / 90.68 | Sentence segmentation |
| DEP_UAS | 91.77 | Unlabeled attachment score |
| DEP_LAS | 89.92 | Labeled attachment score |
| ENTS_P | 84.30 | NER precision |
| ENTS_R | 84.36 | NER recall |
| ENTS_F | 84.33 | NER F-score |

The model page shows the same figures rounded (ENTS_F 0.84, DEP_LAS 0.90, TAG_ACC 0.97).

How to read these (observation): they are measured on the model's own held-out data
(OntoNotes-style news, web and conversation text). Game reviews are a different domain with
product names, slang and lowercase typing, so expect NER on reviews to be lower than 84 F.
Say "reported by Explosion on their evaluation data", never "our accuracy".

## Label scheme

NER (18 labels): `CARDINAL`, `DATE`, `EVENT`, `FAC`, `GPE`, `LANGUAGE`, `LAW`, `LOC`, `MONEY`,
`NORP`, `ORDINAL`, `ORG`, `PERCENT`, `PERSON`, `PRODUCT`, `QUANTITY`, `TIME`, `WORK_OF_ART`.
Meanings are in entities.md.

Parser (dependency labels): `ROOT`, `acl`, `acomp`, `advcl`, `advmod`, `agent`, `amod`,
`appos`, `attr`, `aux`, `auxpass`, `case`, `cc`, `ccomp`, `compound`, `conj`, `csubj`,
`csubjpass`, `dative`, `dep`, `det`, `dobj`, `expl`, `intj`, `mark`, `meta`, `neg`, `nmod`,
`npadvmod`, `nsubj`, `nsubjpass`, `nummod`, `oprd`, `parataxis`, `pcomp`, `pobj`, `poss`,
`preconj`, `predet`, `prep`, `prt`, `punct`, `quantmod`, `relcl`, `xcomp`.

These are ClearNLP-style English labels, not Universal Dependencies. `dobj`, `acomp`, `neg`,
`pobj` exist here; in UD they would be `obj`, `xcomp`/`amod`, `advmod`, `obl`.

There is no GAME, CONSOLE or PLATFORM label. Add those with the entity ruler
(entity-ruler.md).

## Installing

Interactive:

```bash
pip install spacy
python -m spacy download en_core_web_sm
```

From a URL or local file (docs):

```bash
pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.0.0/en_core_web_sm-3.0.0-py3-none-any.whl
pip install /Users/you/en_core_web_sm-3.0.0-py3-none-any.whl
```

In `requirements.txt` (docs example shape, version changed to the current release):

```text
spacy>=3.8.0,<3.9.0
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```

- The docs' own example line uses 3.7.1 with `spacy>=3.0.0,<4.0.0`. The model minor version
  must match the installed spaCy minor version: 3.8.0 needs spaCy 3.8.x.
- The wheel is `py3-none-any`, so the model itself installs anywhere. spaCy itself has
  compiled dependencies; whether the build server's Python version has prebuilt spaCy wheels
  must be checked there (unverified for Netlify).
- Release page checksum for the .whl:
  `1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85`.

Fallback for a static site (observation): run the spaCy step locally, commit the generated
JSON, and let the host only serve files. Then the host never needs spaCy.

## Sanity check after install

```python
import spacy
nlp = spacy.load("en_core_web_sm")
print(spacy.__version__, nlp.meta["version"], nlp.pipe_names)
```

Write both versions into the generated JSON metadata so the site can show them.

## Sources

- https://spacy.io/models/en
- https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0
- https://spacy.io/usage/models
