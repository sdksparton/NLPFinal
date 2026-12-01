# FreqDist and ConditionalFreqDist (nltk.probability)

## FreqDist

API page: `class nltk.probability.FreqDist`, **Bases: Counter**. It is a
`collections.Counter` subclass, so every Counter method works (`most_common`, `update`,
`items`, `keys`, indexing, `+`).

```python
from nltk import FreqDist
from nltk.tokenize import word_tokenize

tokens = [t.lower() for t in word_tokenize(text) if t.isalpha()]
fd = FreqDist(tokens)

fd["game"]            # count of one sample (0 if unseen, no KeyError)
fd.N()                # total number of sample outcomes (tokens counted)
fd.B()                # number of distinct samples (bins)
fd.freq("game")       # relative frequency: count / N
fd.max()              # the most frequent sample
fd.most_common(20)    # list of (sample, count), highest first
fd.hapaxes()          # samples that occur exactly once
```

(`B()` and `hapaxes()` are long-standing FreqDist methods but were not in the part of the API
page that was read; confirm with `dir(fd)` on the installed version.)

Methods listed on the API page: `N()`, `freq(sample)`, `max()`, `most_common(n=None)`,
`plot(*args, title='', cumulative=False, percents=False, show=True, **kwargs)`,
`tabulate(*args, **kwargs)`, `pformat(maxlen=10)`, plus the inherited `items()` and `keys()`.

- `most_common(n=None)`: with no argument it returns every sample, sorted by count.
- `plot` needs Matplotlib. Not useful in a build script; write the counts to JSON instead and
  chart them in the browser.

Writing counts to JSON for the static site:

```python
import json
top = [{"word": w, "count": c} for w, c in fd.most_common(50)]
with open("public/data/top_words.json", "w", encoding="utf-8") as f:
    json.dump(top, f, ensure_ascii=False, indent=2)
```

Updating incrementally across reviews (Counter behaviour):

```python
fd = FreqDist()
for review in reviews:
    fd.update(clean_tokens(review["text"]))
```

## ConditionalFreqDist

API page: "A collection of frequency distributions for a single experiment run under
different conditions." It "can be defined as a function that maps from each condition to the
FreqDist for the experiment under that condition."

Constructor: `ConditionalFreqDist(cond_samples=None)` where `cond_samples` is a sequence of
`(condition, sample)` tuples.

Docs example:

```python
>>> from nltk.probability import ConditionalFreqDist
>>> from nltk.tokenize import word_tokenize
>>> sent = "the the the dog dog some other words that we do not care about"
>>> cfdist = ConditionalFreqDist((len(word), word) for word in word_tokenize(sent))
>>> cfdist[3]
FreqDist({'the': 3, 'dog': 2, 'not': 1})
>>> cfdist[3].freq('the')
0.5
>>> cfdist[3]['dog']
2
```

- `cfdist[condition]` returns a FreqDist. Accessing a condition that does not exist yet
  **creates a new empty FreqDist** for it (so check `in cfdist.conditions()` if that matters).
- `conditions()`: list of the conditions that have been accessed.
- `N()`: total number of sample outcomes across all conditions.
- `tabulate(samples=..., conditions=..., cumulative=False)` prints a table.
- `plot(...)` needs Matplotlib.

## PixelPulse pattern: words by star rating (observation)

The condition is the star rating, the sample is the word. This gives "top words in 1-star
reviews" against "top words in 5-star reviews".

```python
from nltk import ConditionalFreqDist

cfd = ConditionalFreqDist(
    (int(r["rating"]), tok)
    for r in reviews
    for tok in clean_tokens(r["text"])       # lowercased, alphabetic, stopwords removed
)
by_rating = {str(star): cfd[star].most_common(15) for star in sorted(cfd.conditions())}
```

To compare ratings fairly, use `cfd[star].freq(word)` (relative frequency), because the
number of tokens per star rating differs.

JSON keys are always strings, so convert the integer star rating with `str()` yourself rather
than relying on implicit conversion.

## Sources

- https://www.nltk.org/api/nltk.probability.FreqDist.html
- https://www.nltk.org/api/nltk.probability.ConditionalFreqDist.html
- https://www.nltk.org/howto/collocations.html (FreqDist used with bigrams and most_common)
- https://docs.python.org/3/library/json.html
