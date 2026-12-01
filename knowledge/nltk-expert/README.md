# nltk-expert knowledge folder

Reference notes for the NLTK subagent of PixelPulse (Video Game Review Analyzer).
Notes were taken from nltk.org, the NLTK source on GitHub, the VADER README and pyodide.org
on 2026-11-30. Each file ends with the URLs that were actually opened.

| File | What it covers |
| --- | --- |
| tokenizers.md | word_tokenize, sent_tokenize, the punkt_tab resource, TweetTokenizer, RegexpTokenizer |
| stopwords.md | The stopwords corpus, extending the list, why negations must survive for sentiment |
| vader.md | SentimentIntensityAnalyzer, polarity_scores keys, thresholds, the rules and constants in the NLTK source, limits |
| freqdist.md | FreqDist, most_common, ConditionalFreqDist |
| collocations.md | BigramCollocationFinder, PMI and likelihood ratio, frequency and word filters |
| data-downloads.md | nltk.download, exact resource names and folders, NLTK_DATA, nltk.data.path, download_dir on build servers |
| pyodide-notes.md | Running NLTK in the browser with Pyodide and getting the data files into its virtual file system |

Conventions used in these notes:

- "Source says" = read directly from the documentation or source file listed under Sources.
- "Observation" = a conclusion drawn for this project, not a quote from the docs.
- "Unverified" = believed true but not confirmed from a page that was opened.
