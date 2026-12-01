# NLTK stopwords

## What the corpus is

NLTK book, chapter 2, section 4.1: "There is also a corpus of stopwords, that is,
high-frequency words like the, to and also that we sometimes want to filter out of a document
before further processing. Stopwords usually have little lexical content, and their presence
in a text fails to distinguish it from other texts."

```python
>>> from nltk.corpus import stopwords
>>> stopwords.words('english')
['i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours',
 ..., 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very',
 's', 't', 'can', 'will', 'just', 'don', 'should', 'now']
```

- Resource name for the downloader: `stopwords` (`nltk.download('stopwords')`).
- Loader definition in `nltk/corpus/__init__.py`:
  `stopwords = LazyCorpusLoader("stopwords", StopwordsCorpusReader, <file pattern excluding README>, encoding="utf8")`
  so the data lives under `corpora/stopwords/` with one file per language (the fileid is
  `english`, no extension).
- All entries are lowercase. Lowercase a token before testing membership.
- The list printed in the book is the older, shorter version. The installed corpus can be
  longer (unverified exact count); print `len(stopwords.words('english'))` at build time and
  record the number in the method notes rather than quoting a count from memory.

The book's own example of use:

```python
>>> def content_fraction(text):
...     stopwords = nltk.corpus.stopwords.words('english')
...     content = [w for w in text if w.lower() not in stopwords]
...     return len(content) / len(text)
>>> content_fraction(nltk.corpus.reuters.words())
0.7364374824583169
```

## Using it efficiently

`stopwords.words('english')` returns a list. Convert once to a set, outside any loop:

```python
from nltk.corpus import stopwords
STOP = set(stopwords.words('english'))
content = [t.lower() for t in tokens if t.isalpha() and t.lower() not in STOP]
```

## Extending the list for game reviews (observation)

Domain words that appear in nearly every review carry no information for a word cloud or a
frequency chart. Add them as a separate, documented set so the change is visible:

```python
DOMAIN_STOP = {"game", "games", "play", "played", "playing", "one", "get", "got",
               "would", "also", "really", "like"}
STOP_FOR_COUNTS = STOP | DOMAIN_STOP
```

Keep the extra list in a config file and list it on the method page; it is a project choice,
not part of NLTK.

## Why negations matter for sentiment

The standard English list contains negation and intensity words. Visible in the book's
output: `'no'`, `'nor'`, `'not'`, `'don'`, `'t'`, `'too'`, `'very'`, `'so'`, `'most'`, `'more'`,
`'few'`, `'but'`, `'against'`.

VADER (see vader.md) uses exactly these kinds of words:

- Its negation set includes "not", "nor", "never", "without", "isn't", "don't" and friends,
  and flips the valence of a following sentiment word (multiplies by -0.74).
- Its booster dictionary includes the stopwords "very", "so", "most" and "more" (plus
  non-stopwords such as "really" and "extremely"); dampeners include "barely", "kind of",
  "slightly".
- "but" triggers the contrast rule.

So if stopwords are removed before scoring, "not good" becomes "good" and the sign flips.

Rules for PixelPulse (observation):

1. Sentiment scoring: run VADER on the **raw review text**. No stopword removal, no
   lowercasing, no punctuation stripping.
2. Frequency counts and word clouds: remove stopwords (plus the domain list).
3. Collocations where negation is interesting ("not worth", "no way"): build a
   negation-preserving set:

```python
NEGATIONS = {"no", "nor", "not", "never", "don", "t"}
STOP_KEEP_NEG = STOP - NEGATIONS
```

## Sources

- https://www.nltk.org/book/ch02.html (section 4.1 Wordlist Corpora)
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/corpus/__init__.py
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/sentiment/vader.py (negation and booster lists)
