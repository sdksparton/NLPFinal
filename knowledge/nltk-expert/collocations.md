# Collocations (nltk.collocations)

NLTK howto: "Collocations are expressions of multiple words which commonly co-occur."

## Basic use

```python
import nltk
from nltk.collocations import BigramCollocationFinder

bigram_measures = nltk.collocations.BigramAssocMeasures()
finder = BigramCollocationFinder.from_words(tokens)       # tokens: a flat list of strings
finder.nbest(bigram_measures.pmi, 10)                     # top 10 bigrams by PMI
finder.score_ngrams(bigram_measures.likelihood_ratio)     # [((w1, w2), score), ...] sorted
```

- `from_words(words, window_size=2)`: with a larger `window_size` the finder also pairs words
  that have other words between them (the howto uses `window_size = 20`).
- `nbest(score_fn, n)`: the n best n-grams.
- `score_ngrams(score_fn)`: every candidate with its score, best first.
- `above_score(score_fn, min_score)`: candidates above a minimum score.
- `finder.ngram_fd`: FreqDist of the bigram counts (raw frequencies for the JSON output).
- A finder can also be built from two FreqDists:
  `BigramCollocationFinder(word_fd, bigram_fd)` with `bigram_fd = nltk.FreqDist(nltk.bigrams(tokens))`.

## Filters (they mutate the finder, apply before scoring)

```python
finder.apply_freq_filter(3)                                   # drop bigrams seen < 3 times
ignored = set(nltk.corpus.stopwords.words('english'))
finder.apply_word_filter(lambda w: len(w) < 3 or w.lower() in ignored)
finder.apply_ngram_filter(lambda w1, w2: w1 == w2)            # filter on the whole n-gram
```

- `apply_freq_filter(min_freq)`: howto: "it is often important to remove low frequency
  candidates, as we lack sufficient evidence about their significance as collocations".
- `apply_word_filter(fn)`: removes every candidate where `fn(word)` is True for any word in it.
- `apply_ngram_filter(fn)`: `fn` receives all the words of the n-gram as separate arguments.

## Association measures

Scores take the marginals of a contingency table; for bigrams `(n_ii, (n_ix, n_xi), n_xx)`:
count of the bigram, counts of each word, total number of words.

| Measure | Docstring (nltk.metrics.association) | Practical note |
| --- | --- | --- |
| `pmi` | "Scores ngrams by pointwise mutual information, as in Manning and Schutze 5.4." | Rewards rare pairs. Without a frequency filter the top results are pairs seen once. |
| `likelihood_ratio` | "Scores ngrams using likelihood ratios as in Manning and Schutze 5.3.4." | More stable on small corpora, favours frequent meaningful pairs. |
| `raw_freq` | "Scores ngrams by their frequency" | Plain counts divided by total. |
| `student_t` | Student's t test with independence hypothesis | |
| `chi_sq` | Pearson's chi-square | |
| `fisher` | Fisher's Exact Test. "Requires scipy." | Avoid in Pyodide unless scipy is loaded. |

The howto shows the PMI problem directly. On Genesis, unfiltered PMI gives names such as
('Allon', 'Bacuth'); the howto says "While these words are highly collocated, the expressions
are also very infrequent. Therefore it is useful to apply filters, such as ignoring all
bigrams which occur less than three times in the corpus". After `apply_freq_filter(3)` the
list becomes ('gray', 'hairs'), ('Most', 'High'), ('burnt', 'offering') and so on.

Check values from the howto (handy as unit tests):

```python
>>> print('%0.2f' % bigram_measures.pmi(20, (42, 20), 14307668))
18.38
>>> print('%0.2f' % bigram_measures.likelihood_ratio(110, (2552, 221), 31777))
270.72
```

## PixelPulse recipe (observation)

About 300 reviews is a small corpus, so:

1. Tokenize, lowercase, keep alphabetic tokens. Build ONE flat token list, or better, build
   the finder per review with `from_documents` so bigrams do not cross review boundaries
   (`BigramCollocationFinder.from_documents(list_of_token_lists)`; listed in the API, verify
   the call on the installed version).
2. `apply_freq_filter(3)` (try 2 to 5 and note the value used).
3. `apply_word_filter` with the stopword set, keeping negations if "not worth" style pairs
   are wanted (see stopwords.md).
4. Report `likelihood_ratio` as the main ranking and show PMI next to it. Explain on the
   method page that PMI favours rare pairs.

```python
finder = BigramCollocationFinder.from_words(tokens)
finder.apply_freq_filter(3)
finder.apply_word_filter(lambda w: w in STOP)
rows = [{"bigram": " ".join(bg), "llr": round(score, 2), "count": finder.ngram_fd[bg]}
        for bg, score in finder.score_ngrams(bigram_measures.likelihood_ratio)[:25]]
```

Trigrams use the same interface: `TrigramCollocationFinder`, `TrigramAssocMeasures`.

## Sources

- https://www.nltk.org/howto/collocations.html
- https://www.nltk.org/api/nltk.metrics.association.html
- https://www.nltk.org/api/nltk.collocations.html (opened; method list only, details taken from the howto)
