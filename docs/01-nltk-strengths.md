# 01 - What NLTK does best for PixelPulse

NLTK is a toolkit of small, separate tools. You pick the pieces you need and each one is easy to
explain in a report. It is pure Python (plus the `regex` package), which is why it is available
inside Pyodide and can run in the browser.

## Data packages needed

NLTK code and NLTK data are separate. These three data packages are required:

| Package id | Folder in `nltk_data` | Used by | Zip size |
| --- | --- | --- | --- |
| `punkt_tab` | `tokenizers/` | `word_tokenize`, `sent_tokenize` | 4.3 MB (all languages) |
| `stopwords` | `corpora/` | `stopwords.words("english")` | 38 KB |
| `vader_lexicon` | `sentiment/` | `SentimentIntensityAnalyzer` | 90 KB |

```python
import nltk
for pkg in ("punkt_tab", "stopwords", "vader_lexicon"):
    nltk.download(pkg, quiet=True)
```

Why `punkt_tab` and not `punkt`: the NLTK 3.9 release notes (August 2024) say "Avoid need for
pickled models, resolves security vulnerability CVE-2024-39705". From that release the tokenizer
loads the pickle-free `punkt_tab` data. Asking only for `punkt` gives
`LookupError: Resource punkt_tab not found` (NLTK issue #3312).

## Tokenizing: `word_tokenize`

Signature from the docs: `word_tokenize(text, language='english', preserve_line=False)`.
It uses "an improved TreebankWordTokenizer along with PunktSentenceTokenizer".

```python
from nltk.tokenize import word_tokenize

text = "The battery life is terrible. Zelda looks great on the Switch!"
tokens = word_tokenize(text)
# ['The', 'battery', 'life', 'is', 'terrible', '.', 'Zelda', ...]
```

## Stopwords

```python
from nltk.corpus import stopwords

stop = set(stopwords.words("english"))
words = [t.lower() for t in tokens if t.isalpha() and t.lower() not in stop]
```

Add project stopwords by hand ("game", "play"); they would fill the top-words chart.

## Top words: `FreqDist`

`FreqDist` is a counter built for text.

```python
from nltk.probability import FreqDist

fdist = FreqDist(words)
fdist.most_common(20)   # [('controller', 41), ('graphics', 37), ...]
fdist.N()               # total tokens counted
```

## Key phrases: bigram collocations

A collocation is a pair of words that appear together more often than chance.
`BigramCollocationFinder` counts the pairs and `BigramAssocMeasures` scores them.

```python
from nltk.collocations import BigramCollocationFinder
from nltk.metrics import BigramAssocMeasures

bigram_measures = BigramAssocMeasures()
finder = BigramCollocationFinder.from_words(words)
finder.apply_freq_filter(3)                       # drop pairs seen fewer than 3 times
finder.apply_word_filter(lambda w: len(w) < 3)    # drop very short words

finder.nbest(bigram_measures.pmi, 15)                 # rare but tightly bound pairs
finder.nbest(bigram_measures.likelihood_ratio, 15)    # frequent and reliable pairs
```

- **PMI** rewards pairs that almost only appear together. Without `apply_freq_filter` it puts
  pairs seen once or twice at the top, so always filter first. (Standard statistics; the NLTK
  how-to shows the filter but does not explain it.)
- **Likelihood ratio** favours pairs with enough evidence, so it is steadier on ~300 reviews.
  Use it for the main "key phrases" panel and show PMI as a second view.

## Sentiment: VADER

VADER is a lexicon plus rules. No training is needed, it is fast, and every score can be
explained from the word list. That makes it a good fit for a live "type your own review" box.

```python
from nltk.sentiment.vader import SentimentIntensityAnalyzer

sia = SentimentIntensityAnalyzer()
sia.polarity_scores("The graphics are AMAZING but the battery life is terrible.")
# {'neg': ..., 'neu': ..., 'pos': ..., 'compound': ...}
```

- `compound` is one number from -1 (most negative) to +1 (most positive). It is the sum of the
  word scores, adjusted by the rules, then normalized.
- `pos`, `neu`, `neg` are the shares of the text in each class and add up to about 1.

Thresholds given by the VADER authors (vaderSentiment README, "About the Scoring"):

| Label | Rule |
| --- | --- |
| positive | `compound >= 0.05` |
| neutral | `-0.05 < compound < 0.05` |
| negative | `compound <= -0.05` |

These thresholds are not in the NLTK API page. They come from the original VADER project.

Rules visible in the NLTK source constants: booster words such as "very" and "extremely"
(`B_INCR = 0.293`), dampeners such as "barely" (`B_DECR = -0.293`), ALL CAPS emphasis
(`C_INCR = 0.733`), and negation words such as "not" and "never" (`N_SCALAR = -0.74`).
The README also lists punctuation emphasis and the "but" rule (contrastive conjunction).

## VADER's known limits

Stated by the sources:

- It is "specifically attuned to sentiments expressed in social media". Product reviews are a
  different kind of text.
- It gives one score per text. It cannot say which aspect the feeling is about. That is why
  aspect opinions come from spaCy (see 02-spacy-strengths.md).

Expected from how a fixed word list works (to be checked on our sample, not quoted from a source):

- Sarcasm reads as positive ("Great, another crash").
- Gaming words can have the wrong sign: "killer", "sick", "insane", "addictive", "beast".
- Negation only looks a few words back, and long mixed reviews can land near 0.
- Words not in the lexicon (game titles, slang, typos) score 0.

Plan: compare the VADER label with the star rating on the sample and report the agreement rate.

## Sources

- https://www.nltk.org/api/nltk.tokenize.html
- https://www.nltk.org/api/nltk.probability.FreqDist.html
- https://www.nltk.org/howto/collocations.html
- https://www.nltk.org/api/nltk.sentiment.vader.html
- https://www.nltk.org/data.html
- https://www.nltk.org/news.html
- https://github.com/nltk/nltk/issues/3312
- https://github.com/cjhutto/vaderSentiment
- https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/tokenizers/punkt_tab.zip (sizes checked
  with HEAD requests; same path pattern for `corpora/stopwords.zip` and `sentiment/vader_lexicon.zip`)
- https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/sentiment/vader_lexicon.zip (size checked)
