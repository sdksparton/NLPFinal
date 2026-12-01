# VADER limits for game reviews

Each point is tagged:

- [SOURCE] supported by the NLTK VADER source, the VADER README or the paper.
- [OBSERVATION] our own reasoning about game reviews. Treat as a hypothesis and confirm it by
  scoring the example with the installed VADER before putting it on the site.

The lexicon valences of individual words quoted below as "check" were not looked up. Read
them from the lexicon at build time:

```python
from nltk.sentiment.vader import SentimentIntensityAnalyzer
sia = SentimentIntensityAnalyzer()
for w in ["sick", "killer", "addictive", "insane", "beast", "grind", "die", "kill", "no"]:
    print(w, sia.lexicon.get(w))        # None means the word is not in the lexicon
```

## 1. It is a fixed lexicon: one word, one valence

- [SOURCE] VADER looks each token up in a dictionary (`self.lexicon[item_lowercase]`) and
  adjusts that number with rules. There is no model of context or word sense.
- [SOURCE] The lexicon was built for "microblog-like contexts": about 7,500 features rated by
  10 raters on a -4 to +4 scale (README, paper).
- [OBSERVATION] Game reviews use words whose everyday polarity is negative as praise, or as
  neutral descriptions of game content:

| Word | Typical review use | Risk |
| --- | --- | --- |
| sick | "the graphics are sick" (praise) | Scored with its everyday (illness) valence, if present: check |
| killer | "killer soundtrack", "killer app" (praise) | Likely negative valence: check |
| addictive / addicting | "so addictive, can't stop playing" (praise) | Likely negative valence: check |
| insane, crazy, wicked, beast | praise slang | check |
| kill, die, dead, enemy, fight, war, shoot, horror, zombie | plot and mechanics, not opinion | Pulls a neutral description negative |
| hard, difficult, brutal, punishing | praise for some genres, complaint for others | Polarity depends on the player |
| grind, bug, lag, glitch, crash, DLC, pay-to-win | real complaints | May be missing from the lexicon and scored 0: check |

- [OBSERVATION] A positive review of a violent game can therefore come out negative, and a
  complaint made only of game jargon can come out neutral.

## 2. Sarcasm and irony

- [SOURCE] None of the five rules in the paper (punctuation, capitalization, degree modifiers,
  "but", tri-gram negation) deals with sarcasm. The only related item in the source is the
  idiom "yeah right" with valence -2 in `SPECIAL_CASE_IDIOMS`.
- [OBSERVATION] "Great, another game that crashes on launch. Thanks." contains "great" and
  "thanks", so it will lean positive. Sarcastic 1-star reviews are a predictable source of
  "VADER positive, stars negative" disagreements.

## 3. Negation scope

- [SOURCE] Negation is checked only in the three tokens before a sentiment word; a hit
  multiplies the valence by `N_SCALAR = -0.74`. The paper: "By examining the tri-gram preceding
  a sentiment-laden lexical feature, we catch nearly 90% of cases where negation flips polarity
  of the text." So by the authors' own figure roughly one case in ten is missed.
- [SOURCE] The negation list has not, never, none, nothing, without, isn't, don't and so on.
  Plain "no" is not in `NEGATE`.
- [SOURCE] Negation flips and shrinks (x -0.74); it does not produce the opposite strength.
  "not great" is mildly negative, not the mirror of "great".
- [OBSERVATION] Out of reach: "I would not say this game is in any way good" (more than three
  tokens), "I don't think it's fun" (depends on the token distance), "no fun at all" (relies
  on "no" having its own negative valence rather than on the negation rule: check).
- [SOURCE] The NLTK loop takes the position of the FIRST occurrence of a token
  (`first_index[item]`). [OBSERVATION] In "good graphics but the story is not good" the second
  "good" may be scored with the context of the first, missing the negation. Test this exact
  sentence.

## 4. Long, mixed reviews

- [SOURCE] VADER was validated on sentence-length text. The README handles longer texts by
  "decomposing paragraphs, articles/reports/publications, or novels into sentence-level
  analyses". In the paper, Amazon product review snippets scored F1 0.63 against 0.96 for tweets.
- [SOURCE] The compound is a normalized sum, `x / sqrt(x^2 + 15)`. [OBSERVATION] In a long
  review many small positives add up and the compound saturates near +1 or -1, so long reviews
  rarely come out neutral, and a long 3-star "pros and cons" review tends to be pushed to one
  side.
- [SOURCE] Only the first "but" in the text triggers the contrast rule (x0.5 before, x1.5
  after). [OBSERVATION] In a multi-sentence review that single "but" re-weights everything
  before and after it, which is not what the rule was designed for.
- [SOURCE] "!" is counted across the whole string (max 4, 0.292 each) and added to the
  magnitude of whichever sign the sum already has.
- Mitigation: score per sentence with `sent_tokenize` and average, and compare with
  whole-review scoring on the evaluation page.

## 5. What the star rating measures

- [OBSERVATION] Disagreement is not always a VADER error. Stars also reflect delivery, price,
  the seller, a missing code or a defective disc. "Game is amazing but the case arrived
  cracked" at 2 stars is a label problem, not a model problem.

## 6. Surface form

- [SOURCE] The caps boost (0.733) applies only when some but not all words are in capitals.
  A review typed entirely in caps gets no boost.
- [SOURCE] Tokens are split on whitespace and stripped of surrounding punctuation; one-letter
  tokens are dropped; hashtags are not considered ("#BAD is neutral").
- [OBSERVATION] Misspellings and elongations ("amazinggg", "soooo goood") miss the lexicon.
  Scores such as "10/10" or "5 stars" in the text carry no valence for VADER.
- [SOURCE] The NLTK source has no emoji conversion step. [OBSERVATION] Emoji in reviews are
  ignored by the NLTK port.

## How to use this file in the error analysis

1. Collect the disagreements between VADER label and star label.
2. Tag each with one cause: domain word, sarcasm, negation scope, long/mixed review,
   non-text reason for the rating, surface form, or other.
3. Report the counts per cause with one quoted example each.
4. Only claim what the sample shows. If no sarcastic review appears in the disagreements, say
   so instead of listing sarcasm as an observed failure.

## Sources

- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/sentiment/vader.py
- https://raw.githubusercontent.com/cjhutto/vaderSentiment/master/README.rst
- https://github.com/cjhutto/vaderSentiment/blob/master/README.rst
- https://ojs.aaai.org/index.php/ICWSM/article/view/14550
- https://ojs.aaai.org/index.php/ICWSM/article/download/14550/14399
