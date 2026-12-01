# VADER in NLTK (nltk.sentiment.vader)

VADER = Valence Aware Dictionary and sEntiment Reasoner. A lexicon plus rules, no training.
Cite: Hutto, C.J. & Gilbert, E.E. (2014). VADER: A Parsimonious Rule-based Model for Sentiment
Analysis of Social Media Text. ICWSM-14.

## Usage

```python
import nltk
nltk.download('vader_lexicon')
from nltk.sentiment.vader import SentimentIntensityAnalyzer

sia = SentimentIntensityAnalyzer()          # build once, reuse
scores = sia.polarity_scores("The graphics are GREAT, but the story is not good!!")
# {'neg': ..., 'neu': ..., 'pos': ..., 'compound': ...}
```

The constructor default is
`lexicon_file="sentiment/vader_lexicon.zip/vader_lexicon/vader_lexicon.txt"`, loaded with
`nltk.data.load`. The lexicon is read **from inside the zip**, so the zip does not need to be
extracted. Each lexicon line is `word<TAB>mean valence<TAB>...`.

## The four keys

- `neg`, `neu`, `pos`: rounded to 3 decimals. README: "ratios for proportions of text that fall
  in each category (so these should all add up to be 1... or close to it with float operation)".
  They do NOT include the rule adjustments in the same way the compound does.
- `compound`: rounded to 4 decimals, range -1 to +1. Sum of the adjusted valences, normalized
  with `score / sqrt(score*score + alpha)`, alpha = 15. README: "the most useful metric if you
  want a single unidimensional measure of sentiment".

## Conventional thresholds (VADER README, "About the Scoring")

- positive: compound >= 0.05
- neutral: compound > -0.05 and compound < 0.05
- negative: compound <= -0.05

```python
def label(compound):
    if compound >= 0.05:  return "positive"
    if compound <= -0.05: return "negative"
    return "neutral"
```

## How the rules work (constants read from the NLTK source)

| Rule | Constant | Behaviour in the source |
| --- | --- | --- |
| Boosters / dampeners | `B_INCR = 0.293`, `B_DECR = -0.293` | Looked for in the 3 tokens before a sentiment word. Effect is scaled 0.95 at distance 2 and 0.9 at distance 3. Sign follows the valence. |
| ALL CAPS | `C_INCR = 0.733` | Added to a sentiment word in caps only if SOME but not ALL words are caps (`allcap_differential`). An all-caps review gets no boost. |
| Negation | `N_SCALAR = -0.74` | If one of the 3 preceding tokens is in `NEGATE` or contains "n't", valence is multiplied by -0.74. |
| "never so/this" | x1.5 or x1.25 | "never so good" intensifies instead of negating. |
| "least" | `N_SCALAR` | "least good" is negated unless preceded by "at" or "very". |
| "but" | x0.5 before, x1.5 after | Sentiment before the first "but" is halved, after it is multiplied by 1.5. |
| Exclamation marks | 0.292 each | `text.count("!")`, capped at 4, added to the magnitude of the sum. |
| Question marks | 0.18 each | Only when there are 2 or 3; more than 3 gives a flat 0.96. |
| Idioms | `SPECIAL_CASE_IDIOMS` | "the bomb" 3, "the shit" 3, "bad ass" 1.5, "yeah right" -2, "cut the mustard" 2, "kiss of death" -1.5, "hand to mouth" -2. |

`NEGATE` includes: not, never, none, nope, nor, nothing, nowhere, neither, without, rarely,
seldom, despite, cannot, and the contractions (isn't, don't, wasn't, won't, ... with and
without the apostrophe). Note: plain "no" is not in `NEGATE`.

Boosters include: absolutely, completely, extremely, really, so, very, totally, incredibly,
hella, uber, more, most. Dampeners include: almost, barely, hardly, kind of, kinda, less,
little, slightly, somewhat, sort of.

The lexicon (README): just over 7,500 features rated by 10 human raters on a scale of -4 to +4;
kept if the mean was non-zero and the standard deviation under 2.5. Examples given: "okay" 0.9,
"good" 1.9, "great" 3.1, "horrible" -2.5, "sucks" and "sux" -1.5.

## Preprocessing rules that follow from the source

- Tokenization inside VADER is `text.split()` with leading and trailing punctuation stripped.
  Pass a **plain string**, not a token list.
- Tokens of length 1 are dropped.
- Do not lowercase (kills the caps rule), do not strip punctuation (kills "!" and "?" rules,
  and contractions), do not remove stopwords (kills negation and boosters).
- Docstring note: "Hashtags are not taken into consideration (e.g. #BAD is neutral)".
- The NLTK port shown in the source has no emoji conversion step; the README's emoji support
  describes the standalone `vaderSentiment` package (observation from reading the source).

## Known limits

- Built and validated on short social media text. The README demonstrates longer texts by
  "decomposing paragraphs, articles/reports/publications, or novels into sentence-level
  analyses". For a multi-sentence review, score each sentence (`sent_tokenize`) and average
  the compounds, or score the whole review and state which was done.
- `!` and `?` are counted over the whole string passed in, so a long review with four "!" gets
  the maximum punctuation boost regardless of where they are.
- Only the first "but" is used.
- Source detail: the loop uses the index of the FIRST occurrence of each token
  (`first_index[item]`), so a repeated word is scored with the context of its first occurrence.
  "good ... not good" may score the second "good" without the negation (observation from the
  source; test before relying on it).
- Negation window is 3 tokens. "not at all what I would call good" is out of reach.
- No sarcasm or irony handling, no word-sense disambiguation: a word has one valence whatever
  the domain. See knowledge/nlp-evaluator/vader-limits.md for game-review examples.
- In the paper, F1 on Amazon product review snippets was 0.63 (0.96 on tweets).

## Sources

- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/sentiment/vader.py
- https://github.com/cjhutto/vaderSentiment/blob/master/README.rst
- https://raw.githubusercontent.com/cjhutto/vaderSentiment/master/README.rst
- https://ojs.aaai.org/index.php/ICWSM/article/view/14550 (abstract and PDF)
