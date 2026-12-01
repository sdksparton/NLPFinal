---
name: manage-nltk-data
description: "Download and package NLTK data for the build server and the browser."
---

# Manage nltk data

Download and package NLTK data for the build server and the browser.

## Steps
1. Build: `nltk.download(pkg, download_dir='.nltk_data')` for `punkt_tab`, `stopwords`, `vader_lexicon`.
2. Add the folder to `nltk.data.path`.
3. Browser: zip only the English files into `site/py/nltk_data.zip`.

## Check
The build fails with a clear message if a package cannot be downloaded.

## Shared by
`nltk-expert`, `build-pipeline-engineer`, `pyodide-engineer`
