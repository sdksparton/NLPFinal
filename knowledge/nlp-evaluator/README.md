# nlp-evaluator knowledge folder

Reference notes for the evaluation subagent of PixelPulse (Video Game Review Analyzer).
Its job is to say how well the NLTK and spaCy outputs match reality and where they fail.
Notes were taken from the scikit-learn user guide, the VADER paper and README, the NLTK VADER
source and spacy.io on 2026-11-30. Each file ends with the URLs that were actually opened.

| File | What it covers |
| --- | --- |
| evaluation-method.md | Comparing VADER labels with star ratings as a weak label; accuracy, precision, recall, F1, confusion matrix |
| ner-error-types.md | How spaCy's Scorer evaluates NER, and the error categories to look for in a manual check |
| vader-limits.md | Sarcasm, negation scope and game-domain words; what the paper supports and what is our own observation |

Conventions used in these notes:

- "Paper", "README", "docs", "source" = read from the page listed under Sources.
- "Observation" = our own reasoning about game reviews. It is a hypothesis to test on the
  sample, not a published result.
- No number in these notes is a PixelPulse result. Project numbers come only from running the
  evaluation script on the sampled reviews.
