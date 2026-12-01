# 05 - Why PixelPulse uses both NLTK and spaCy

The two libraries answer different questions. NLTK answers "which words and phrases, and how
positive?". spaCy answers "who and what is mentioned, and what is being said about it?".
Neither covers the whole app alone.

## Comparison

| Topic | NLTK | spaCy |
| --- | --- | --- |
| Design | A box of separate tools you combine yourself | One trained pipeline that returns an annotated `Doc` |
| Main output | Lists, counts and scores | Tokens with POS, lemma, grammar links and entity labels |
| Sentiment | Built in: VADER lexicon and rules | Not included in `en_core_web_sm` |
| Word counts | `FreqDist` | No counter of its own |
| Key phrases | `BigramCollocationFinder` with PMI and likelihood ratio | Noun chunks (grammar-based, not statistical) |
| Named entities | Not used here | `ner` with 18 labels, plus EntityRuler for custom names |
| Grammar | Not used here | Dependency parser (UAS 0.92 reported) |
| Lemmas | Not used here | Rule-based lemmatizer in the pipeline |
| Models and data | Small data files: `punkt_tab`, `stopwords`, `vader_lexicon` | `en_core_web_sm`, 12 MB, trained on OntoNotes 5 |
| Explaining results | Easy: every score traces to a word list or a count | Harder: predictions come from a trained model |
| Runs in the browser | Yes. NLTK 3.9.4 is a Pyodide package | No. Not in the Pyodide package list |
| Runs at Netlify build | Yes | Yes |
| Licence | Apache 2.0 | MIT (library and model) |
| Main weakness here | No idea of grammar or of what a word refers to | No sentiment; small model makes entity mistakes on review text |

## Which panel each library powers

| App panel | Library | Method | Runs |
| --- | --- | --- | --- |
| Overall sentiment (positive / neutral / negative) | NLTK | VADER `compound` with the 0.05 thresholds | build + browser |
| Sentiment vs star rating | NLTK | VADER label compared with `rating` | build |
| Top words | NLTK | `word_tokenize`, stopwords, `FreqDist.most_common` | build + browser |
| Key phrases | NLTK | `BigramCollocationFinder`, likelihood ratio and PMI | build |
| People, places, brands | spaCy | `doc.ents` (`PERSON`, `GPE`, `LOC`, `ORG`, `PRODUCT`) | build |
| Consoles and game titles | spaCy | EntityRuler patterns added before `ner` | build |
| Most discussed aspects | spaCy | `doc.noun_chunks` grouped by root lemma | build |
| Aspect opinions ("battery life" -> "terrible") | spaCy | dependency rules: `amod`, `nsubj` + `acomp`, `neg` | build |
| Highlighted review view | spaCy | `displacy.render(style="ent")` saved as HTML | build |
| Analyze your own review | NLTK | VADER, tokens, top words, live in Pyodide | browser |

## Where they work together

- **Aspect sentiment.** spaCy finds the pair ("battery life", "terrible"). NLTK's VADER scores
  the opinion word or its sentence. The panel can then colour each aspect red or green. This is
  the one feature that needs both libraries at once.
- **Two views of "important phrases".** NLTK collocations are statistical (words that occur
  together often). spaCy noun chunks are grammatical (real noun phrases). Showing both side by
  side makes the difference between the approaches visible.
- **Cross-check.** When VADER says positive but the aspect pairs are mostly negative, the review
  is probably mixed or sarcastic. The app can flag those.

## Why the live box is NLTK only

The live box must run in the browser because the site has no server and Netlify Functions do
not offer Python. Pyodide ships NLTK but not spaCy. So the live box shows sentiment, tokens and
top words, and the page states plainly that entity and aspect panels come from the build-time
analysis of the dataset. See 04-netlify-architecture.md.

## One-sentence answer for the presentation

NLTK gives fast, explainable counts and sentiment that can even run in the visitor's browser;
spaCy gives the grammar and entity structure needed to say what each opinion is about; the app
needs both to go from "this review is negative" to "the battery life is what they disliked".

## Sources

- https://www.nltk.org/api/nltk.sentiment.vader.html
- https://www.nltk.org/howto/collocations.html
- https://www.nltk.org/api/nltk.probability.FreqDist.html
- https://github.com/cjhutto/vaderSentiment
- https://spacy.io/models/en
- https://spacy.io/usage/linguistic-features
- https://spacy.io/usage/rule-based-matching
- https://spacy.io/usage/visualizers
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- https://pypi.org/project/nltk/
- https://docs.netlify.com/build/functions/get-started/
