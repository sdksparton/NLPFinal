# Evaluation method: VADER labels against star ratings

## The idea

There are no hand-labelled sentiment labels for the sampled reviews. Each review does have a
star rating (`rating`, 1.0 to 5.0) given by its author. The rating is used as a **weak label**:
a cheap, imperfect stand-in for the true sentiment of the text.

Mapping used in this project (a convention we chose, not from a paper):

| Stars | Weak label |
| --- | --- |
| 1, 2 | negative |
| 3 | neutral |
| 4, 5 | positive |

VADER side, thresholds from the VADER README ("Typical threshold values"), also the ones the
paper used ("classification thresholds set at -0.05 and +0.05"):

| Compound | Predicted label |
| --- | --- |
| >= 0.05 | positive |
| > -0.05 and < 0.05 | neutral |
| <= -0.05 | negative |

Why the weak label is imperfect (observations to state on the method page):

- Stars rate the product and the purchase (shipping, price, a broken disc), not only the
  feelings in the text. "Arrived late, game is fantastic" can be 2 stars with positive text.
- 3 stars is usually mixed sentiment, not absence of sentiment. VADER's neutral band is a
  narrow slice around zero, so the "neutral" class will score badly. Report results both
  3-class and 2-class (dropping 3-star reviews) and say which is which.
- A disagreement is therefore not always a VADER error. Read the disagreements.

## Metric definitions (scikit-learn user guide)

Accuracy: "the fraction (default) or the count (normalize=False) of correct predictions."

    accuracy(y, y_hat) = (1 / n_samples) * sum over i of 1(y_hat_i == y_i)

Confusion matrix: "By definition, entry i,j in a confusion matrix is the number of
observations actually in group i, but predicted to be in group j." Rows are the true (star)
labels, columns are the predicted (VADER) labels. `normalize` can be `'true'` (divide by row
sums), `'pred'` (column sums) or `'all'`.

Precision and recall: "Intuitively, precision is the ability of the classifier not to label as
positive a sample that is negative, and recall is the ability of the classifier to find all
the positive samples."

    precision = tp / (tp + fp)
    recall    = tp / (tp + fn)
    F_beta    = (1 + beta^2) * precision * recall / (beta^2 * precision + recall)
    F1        = 2 * precision * recall / (precision + recall)        (beta = 1)

For more than two classes, each class is treated as "positive" in turn, then averaged:

- "macro" "simply calculates the mean of the binary metrics, giving equal weight to each class."
- "weighted" weights each class's score "by its presence in the true data sample."
- "micro" "gives each sample-class pair an equal contribution to the overall metric".

Balanced accuracy: "the macro-average of recall scores per class". It "avoids inflated
performance estimates on imbalanced datasets."

## Why macro F1 and the confusion matrix matter here

Amazon ratings are skewed toward 5 stars. A classifier that always says "positive" gets high
accuracy on an unbalanced sample. Two protections:

1. Sample stratified by star rating (see dataset-curator/sampling.md), so classes are balanced
   by design. State the per-star counts.
2. Report macro-averaged precision, recall and F1 and the full confusion matrix, not accuracy
   alone.

## Computing it

With scikit-learn at build time:

```python
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

LABELS = ["negative", "neutral", "positive"]
y_true = [star_label(r["rating"]) for r in reviews]
y_pred = [vader_label(r["compound"]) for r in reviews]

acc = accuracy_score(y_true, y_pred)
cm = confusion_matrix(y_true, y_pred, labels=LABELS)          # rows true, columns predicted
report = classification_report(y_true, y_pred, labels=LABELS, output_dict=True, zero_division=0)
```

Without scikit-learn (keeps the build dependency-free; same definitions):

```python
def prf(y_true, y_pred, cls):
    tp = sum(t == cls and p == cls for t, p in zip(y_true, y_pred))
    fp = sum(t != cls and p == cls for t, p in zip(y_true, y_pred))
    fn = sum(t == cls and p != cls for t, p in zip(y_true, y_pred))
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return prec, rec, f1

macro_f1 = sum(prf(y_true, y_pred, c)[2] for c in LABELS) / len(LABELS)
```

Write to the evaluation JSON: n, per-star counts, the label mapping, thresholds, accuracy,
per-class precision / recall / F1 / support, macro F1, the 3x3 matrix, and the ids of
disagreeing reviews for the error-analysis page.

## What the paper reports (context, not a target)

Hutto & Gilbert (2014), with thresholds at -0.05 and +0.05, against human intensity ratings:

| Corpus in the paper | Correlation | Precision | Recall | F1 |
| --- | --- | --- | --- | --- |
| Social media text (4,200 tweets) | 0.881 | 0.99 | 0.94 | 0.96 |
| Amazon.com product reviews (3,708 snippets) | 0.565 | 0.78 | 0.55 | 0.63 |
| Movie reviews (10,605 snippets) | 0.451 | 0.70 | 0.55 | 0.61 |
| NY Times editorials (5,190 snippets) | 0.492 | 0.69 | 0.49 | 0.55 |

The abstract's headline is the tweet figure: "VADER outperforms individual human raters (F1
Classification Accuracy = 0.96 and 0.84, respectively)".

Differences from our setup, to state when quoting these: the paper's product reviews are
"3,708 sentence-level snippets from 309 customer reviews on 5 different products" (from Hu &
Liu 2004), scored per sentence against averaged human ratings. PixelPulse scores whole
reviews against the author's star rating. The numbers are not directly comparable; the paper
does show that reviews are harder for VADER than tweets.

## Reporting rules

- Say "agreement with star ratings", not "accuracy of sentiment".
- Give n and the class balance next to every number.
- About 300 reviews is a small sample. Round to two decimals and do not rank small differences.
- Show at least 5 real disagreements with a one-line reason each (see vader-limits.md).

## Sources

- https://scikit-learn.org/stable/modules/model_evaluation.html
- https://ojs.aaai.org/index.php/ICWSM/article/view/14550 (abstract)
- https://ojs.aaai.org/index.php/ICWSM/article/download/14550/14399 (paper PDF)
- https://github.com/cjhutto/vaderSentiment/blob/master/README.rst (About the Scoring)
- https://amazon-reviews-2023.github.io/ (the rating field)
