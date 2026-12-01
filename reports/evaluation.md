# Evaluation: how good is the NLP?

Owner: `nlp-evaluator` (Sage). The numbers below come from `reports/build-report.md`, which `pipeline/build.py` rewrites on every build. Sample: 300 video game reviews, 60 per star rating.

## 1. NLTK: VADER against the star ratings

Stars are used as a rough answer key: 1-2 stars = negative, 3 = neutral, 4-5 = positive. This is a weak label. A person can give 4 stars and still spend the whole review on the one thing they disliked.

| Measure | Result |
|---|---|
| Three-class accuracy | 57.3% (172 of 300) |
| Accuracy without 3-star reviews | 69.6% (167 of 240) |
| Macro F1 | 0.456 |

"Accuracy" here means agreement with the star label, not the true sentiment of the text.

| class | precision | recall | F1 | reviews |
|---|---|---|---|---|
| positive | 0.546 | 0.942 | 0.691 | 120 |
| neutral | 0.333 | 0.083 | 0.133 | 60 |
| negative | 0.692 | 0.45 | 0.545 | 120 |

| stars say \ VADER says | positive | neutral | negative |
|---|---|---|---|
| positive (120) | 113 | 3 | 4 |
| neutral (60) | 35 | 5 | 20 |
| negative (120) | 59 | 7 | 54 |

What this shows:

- **VADER leans positive.** It called 207 of 300 reviews positive, although only 120 have 4 or 5 stars. Recall for positive is 0.94, but precision is only 0.55.
- **It misses about half of the unhappy reviews.** 59 of the 120 low-star reviews were scored positive. Typical case: "The keyboard itself is great! Types great! But a HUGE drawback..." (2 stars, VADER +0.99). VADER adds up word scores. It cannot tell that the praise is the set-up and the complaint is the point.
- **It almost never says neutral.** Only 15 reviews landed between -0.05 and +0.05, so 3-star reviews are nearly always counted wrong. A review with mixed feelings has plenty of emotional words; it is not neutral text.
- **Game vocabulary works against it.** "a poor man's GTA 5" and "fighting games" pull two happy 4-star reviews negative (VADER -0.49 and -0.50).
- The mean compound score rises from 1 to 5 stars (1 star: -0.13, 2: +0.23, 3: +0.22, 4: +0.68, 5: +0.80; 60 reviews each), but 2-star and 3-star reviews are level and both positive on average. VADER follows the broad trend, not the fine steps, and single reviews are often wrong.

For comparison, the VADER paper (Hutto and Gilbert, 2014) reports much weaker results on Amazon product reviews than on tweets. The setups differ (the paper scores sentence snippets against human ratings; we score whole reviews against the author's stars), so the numbers are not directly comparable, but the direction is the same.

## 2. spaCy: entities against a hand-checked sample

Method: every 3rd entity from `en_core_web_sm` and every 4th entity from the EntityRuler, in review order, was checked by hand against the review text (102 entities, stored in `data/ner_gold.json`). An entity counts as right only if it is a real named thing **and** the label is right.

| Source | Before fix round | After fix round |
|---|---|---|
| `en_core_web_sm` | 8 of 55 = 14% | 8 of 39 = 20% |
| EntityRuler | 46 of 46 = 100% | 46 of 46 = 100% |

Read these numbers with three caveats:

- **The fix round was made after looking at this same sample**, and the "after" column is measured on it. The jargon list contains words that are in the sample (USB, RGB, FPS, DLC, LOL, LOT, AC). The "after" precision is therefore optimistic; it has not been checked on fresh entities.
- **The "before" column is not the true starting state.** The build computes it by turning the jargon filter off, but the new ruler patterns stay on. So "SNES" (sampled from the model, which had called it an organization) is now counted as a correct ruler entity in both columns, and "steam" (sampled from the ruler, marked in the gold file as not a named thing) no longer matches anything, because the ruler now finds "Steam Deck", and is left out of both columns. Before the fix round the ruler did have one hand-checked mistake. This is also why the columns add up to 101 and 85, not 102.
- **The samples are small.** 39 model entities and 46 ruler entities. The move from 14% to 20% comes only from removing 16 wrong entities; the number of right ones stayed at 8.

What this shows:

- **The small model is the wrong tool for game reviews on its own.** It was trained on news and web text. In reviews it tags capitalised or unusual words as names: "Heavensward" (a game expansion) and "Galaxian" (an arcade game) as people, "USB", "RGB", "FPS" and "LOVED" as organizations, "kinda" as a country.
- **The model's own reported score (about 84 F1 on its test data) does not carry over to a new domain.** This is the main lesson of the project.
- **Rules beat the model here.** The EntityRuler knows 186 patterns for consoles, brands and game series and was right on all 46 ruler entities counted by the build (its one earlier mistake, "steam" in "steam deck", is described above). Its limit is coverage: it only finds what is in its list, and recall was not measured for either source.

### The fix round

After the first measurement the spaCy expert made two changes, and the evaluation was run again:

1. A jargon filter drops model entities such as USB, RGB, DLC, FPS, AI and LOL, and single lower-case words. This removed 16 wrong entities from the sample and no right ones.
2. New ruler patterns for "Steam Deck" (it had matched as "Steam"), "SNES" and "NES" (the model had called them organizations).

Precision for the model went from 14% to 20%. That is still low. The honest conclusion is that the model's PERSON, ORG and GPE output should be read as "candidates", and the page labels every entity with where it came from so a reader can tell.

## 3. NLTK + spaCy: aspect opinions

spaCy found 732 adjective-noun pairs with two dependency patterns (`amod`, and `nsubj` + `acomp`). VADER gave a non-zero score to 278 of them; the rest are plain descriptions such as "new controller". 22 aspects have three or more scored opinions.

Not measured: there is no hand-labelled answer key for aspect pairs, so no accuracy is claimed for this panel. From reading the output, the usual errors are parse errors on sentences without punctuation and pairs where the adjective is not really an opinion ("original controller" scores positive because "original" is in the VADER lexicon).

## 4. What would make it better

- A sentiment model trained on reviews instead of a general word list.
- A larger spaCy model, or training the NER on labelled game reviews.
- More ruler patterns, built from a list of game titles.
- A hand-labelled set of aspect pairs so that panel can be measured too.
