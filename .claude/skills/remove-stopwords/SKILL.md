---
name: remove-stopwords
description: "Remove filler words before counting. Use for top words and key phrases, never before VADER."
---

# Remove stopwords

Remove filler words before counting. Use for top words and key phrases, never before VADER.

## Steps
1. Load `stopwords.words('english')`.
2. Add the project's game-review filler list (`DOMAIN_STOPWORDS`).
3. Drop words shorter than three letters.

## Check
'the' and 'is' are gone; 'battery' and 'controller' remain.

## Shared by
`nltk-expert`
