"""NLTK part of PixelPulse.

Owner: nltk-expert agent.

This one file runs in two places:
  1. In CPython while Netlify builds the site (imported by pipeline/build.py).
  2. In the visitor's browser through Pyodide (copied to site/py/ by the build)
     for the "Analyze your own review" box.

It only needs NLTK plus three NLTK data packages: punkt_tab, stopwords and
vader_lexicon.
"""
from __future__ import annotations

from collections import Counter

import nltk
from nltk import FreqDist
from nltk.collocations import BigramAssocMeasures, BigramCollocationFinder
from nltk.corpus import stopwords
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from nltk.tokenize import sent_tokenize, word_tokenize

NLTK_PACKAGES = ("punkt_tab", "stopwords", "vader_lexicon")

# Words that are too common in game reviews to tell us anything.
DOMAIN_STOPWORDS = {
    "game", "games", "would", "could", "get", "got", "one", "also", "even",
    "im", "ive", "dont", "didnt", "doesnt", "cant", "really", "much", "like",
    "use", "used", "using", "play", "played", "playing", "buy", "bought",
    "thing", "things", "lot", "bit", "way", "make", "made", "go", "going",
    "still", "well", "back", "first", "time", "want", "need", "know", "say",
}

POS_THRESHOLD = 0.05
NEG_THRESHOLD = -0.05

_sia: SentimentIntensityAnalyzer | None = None
_stop: set[str] | None = None


def add_data_path(path: str) -> None:
    """Tell NLTK where its data lives (build folder or Pyodide's /nltk_data)."""
    if path not in nltk.data.path:
        nltk.data.path.insert(0, path)


def analyzer() -> SentimentIntensityAnalyzer:
    global _sia
    if _sia is None:
        _sia = SentimentIntensityAnalyzer()
    return _sia


def stop_set() -> set[str]:
    global _stop
    if _stop is None:
        _stop = set(stopwords.words("english")) | DOMAIN_STOPWORDS
    return _stop


# --------------------------------------------------------------------------
# Single-text helpers
# --------------------------------------------------------------------------
def tokenize(text: str) -> list[str]:
    """Punkt + Treebank tokens, exactly as NLTK returns them."""
    return word_tokenize(text)


def words(text: str) -> list[str]:
    """Lower-cased alphabetic tokens (punctuation and numbers dropped)."""
    return [t.lower() for t in tokenize(text) if t.isalpha()]


def content_words(text: str) -> list[str]:
    """Words left after stopword removal."""
    stop = stop_set()
    return [w for w in words(text) if w not in stop and len(w) > 2]


def label_for(compound: float) -> str:
    """The standard VADER cut-offs: >= 0.05 positive, <= -0.05 negative."""
    if compound >= POS_THRESHOLD:
        return "positive"
    if compound <= NEG_THRESHOLD:
        return "negative"
    return "neutral"


def sentiment(text: str) -> dict:
    scores = analyzer().polarity_scores(text)
    return {
        "compound": round(scores["compound"], 4),
        "pos": round(scores["pos"], 3),
        "neu": round(scores["neu"], 3),
        "neg": round(scores["neg"], 3),
        "label": label_for(scores["compound"]),
    }


def phrase_score(phrase: str) -> float:
    """VADER compound score of a short phrase such as 'not very good'."""
    return round(analyzer().polarity_scores(phrase)["compound"], 4)


def analyze_one(text: str) -> dict:
    """Everything the live box shows for one review. JSON-friendly."""
    text = (text or "").strip()
    tokens = tokenize(text)
    lexicon = analyzer().lexicon
    stop = stop_set()

    marked = []
    for tok in tokens:
        low = tok.lower()
        valence = lexicon.get(low)
        marked.append(
            {
                "t": tok,
                "stop": low in stop,
                "alpha": tok.isalpha(),
                "v": round(valence, 2) if valence is not None else None,
            }
        )

    sentences = []
    for sent in sent_tokenize(text):
        s = sentiment(sent)
        sentences.append({"text": sent, "compound": s["compound"], "label": s["label"]})

    kept = content_words(text)
    return {
        "overall": sentiment(text),
        "tokens": marked,
        "token_count": len(tokens),
        "word_count": sum(1 for t in tokens if t.isalpha()),
        "sentence_count": len(sentences),
        "sentences": sentences,
        "content_words": kept,
        "top_words": FreqDist(kept).most_common(8),
        "bigrams": [" ".join(b) for b in nltk.bigrams(kept)][:12],
    }


# --------------------------------------------------------------------------
# Whole-dataset statistics (build time only)
# --------------------------------------------------------------------------
def top_words(texts: list[str], n: int = 25) -> list[dict]:
    fd = FreqDist()
    for text in texts:
        fd.update(content_words(text))
    return [{"word": w, "count": c} for w, c in fd.most_common(n)]


def key_phrases(texts: list[str], n: int = 24, min_freq: int = 3) -> list[dict]:
    """Bigram collocations ranked by the likelihood-ratio measure.

    Bigrams are collected per review so a phrase never spans two reviews.
    Stopwords are filtered AFTER counting, so only words that really sat
    next to each other can form a phrase.
    """
    stop = stop_set()
    finder = BigramCollocationFinder.from_documents(words(t) for t in texts)
    finder.apply_freq_filter(min_freq)
    finder.apply_word_filter(lambda w: w in stop or len(w) < 3)
    measures = BigramAssocMeasures()
    out = []
    for (w1, w2), score in finder.score_ngrams(measures.likelihood_ratio)[:n]:
        out.append(
            {
                "phrase": f"{w1} {w2}",
                "count": finder.ngram_fd[(w1, w2)],
                "score": round(score, 1),
            }
        )
    return out


def corpus_stats(reviews: list[dict]) -> dict:
    """reviews: dicts with 'text', 'rating' and a 'vader' result."""
    labels = Counter(r["vader"]["label"] for r in reviews)
    by_label = {
        lab: [r["text"] for r in reviews if r["vader"]["label"] == lab]
        for lab in ("positive", "neutral", "negative")
    }
    by_star = []
    for star in range(1, 6):
        rows = [r for r in reviews if r["rating"] == star]
        comp = [r["vader"]["compound"] for r in rows]
        mix = Counter(r["vader"]["label"] for r in rows)
        by_star.append(
            {
                "star": star,
                "count": len(rows),
                "mean_compound": round(sum(comp) / len(comp), 3) if comp else 0,
                "positive": mix["positive"],
                "neutral": mix["neutral"],
                "negative": mix["negative"],
            }
        )

    all_tokens = [t for r in reviews for t in tokenize(r["text"])]
    all_words = [t.lower() for t in all_tokens if t.isalpha()]
    kept = [w for w in all_words if w not in stop_set() and len(w) > 2]
    texts = [r["text"] for r in reviews]
    return {
        "labels": {k: labels[k] for k in ("positive", "neutral", "negative")},
        "by_star": by_star,
        "token_total": len(all_tokens),
        "word_total": len(all_words),
        "content_word_total": len(kept),
        "vocabulary": len(set(all_words)),
        "sentence_total": sum(len(sent_tokenize(t)) for t in texts),
        "top_words": {
            "all": top_words(texts),
            "positive": top_words(by_label["positive"]),
            "negative": top_words(by_label["negative"]),
        },
        "key_phrases": key_phrases(texts),
    }
