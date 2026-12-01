# NLTK tokenizers

## word_tokenize and sent_tokenize

Signatures (nltk.tokenize API page):

```python
nltk.tokenize.sent_tokenize(text, language='english')
nltk.tokenize.word_tokenize(text, language='english', preserve_line=False)
```

- `sent_tokenize` returns a sentence-tokenized copy of the text using NLTK's recommended
  sentence tokenizer, "currently PunktSentenceTokenizer for the specified language".
- `word_tokenize` uses "an improved TreebankWordTokenizer along with PunktSentenceTokenizer".
  It first splits into sentences, then tokenizes each sentence. So `word_tokenize` ALSO needs
  the Punkt data unless `preserve_line=True` (then no sentence splitting is done).

Example from the docs:

```python
>>> from nltk.tokenize import sent_tokenize, word_tokenize
>>> s = '''Good muffins cost $3.88\nin New York.  Please buy me
... two of them.\n\nThanks.'''
>>> word_tokenize(s)
['Good', 'muffins', 'cost', '$', '3.88', 'in', 'New', 'York', '.',
 'Please', 'buy', 'me', 'two', 'of', 'them', '.', 'Thanks', '.']
>>> sent_tokenize(s)
['Good muffins cost $3.88\nin New York.', 'Please buy me\ntwo of them.', 'Thanks.']
```

Treebank-style tokenization splits contractions and keeps punctuation as separate tokens,
so filter with `tok.isalpha()` (or similar) before counting words.

## The punkt_tab resource (important)

Read from the current NLTK source (`nltk/tokenize/__init__.py` and `nltk/tokenize/punkt.py`):

```python
def sent_tokenize(text, language="english"):
    tokenizer = _get_punkt_tokenizer(language)   # -> PunktTokenizer(language), lru_cached
    return tokenizer.tokenize(text)

class PunktTokenizer(PunktSentenceTokenizer):
    def load_lang(self, lang="english"):
        lang_dir = find(f"tokenizers/punkt_tab/{lang}/")
        self._params = load_punkt_params(lang_dir)
```

- The resource to download is **`punkt_tab`**, not the old pickled `punkt`.
  `nltk.download('punkt_tab')`.
- It is looked up at `tokenizers/punkt_tab/english/` inside an nltk_data folder.
- `load_punkt_params` reads four plain-text files from that folder:
  `collocations.tab`, `sent_starters.txt`, `abbrev_types.txt`, `ortho_context.tab`.
- A missing file raises `LookupError` telling you to "reinstall it with nltk.download('punkt_tab')".
- Why it changed: the NLTK release notes for 3.9 (August 2024) say
  "Avoid need for pickled models, resolves security vulnerability CVE-2024-39705".

## TweetTokenizer (nltk.tokenize.casual)

"Twitter-aware tokenizer, designed to be flexible and easy to adapt to new domains."
Regex based, so it needs **no data download**. Useful for informal review text.

```python
TweetTokenizer(preserve_case=True, reduce_len=False, strip_handles=False, match_phone_numbers=True)
```

- `preserve_case=False` downcases everything except emoticons.
- `reduce_len=True` replaces repeated character runs of length 3 or more with length 3
  ("waaaaayyyy" -> "waaayyy").
- `strip_handles=True` removes @handles.

```python
>>> from nltk.tokenize import TweetTokenizer
>>> tknzr = TweetTokenizer(strip_handles=True, reduce_len=True)
>>> tknzr.tokenize('@remy: This is waaaaayyyy too much for you!!!!!!')
[':', 'This', 'is', 'waaayyy', 'too', 'much', 'for', 'you', '!', '!', '!']
```

It keeps emoticons such as `:-)` and `<3` as single tokens (docs example).

## RegexpTokenizer (nltk.tokenize.regexp)

```python
RegexpTokenizer(pattern, gaps=False, discard_empty=True,
                flags=re.UNICODE | re.MULTILINE | re.DOTALL)
```

- `pattern`: must not contain capturing parentheses; use `(?:...)`.
- `gaps=False`: the pattern matches the tokens. `gaps=True`: the pattern matches the separators.
- `discard_empty`: drop empty tokens (only possible when `gaps=True`).
- No data download needed.

```python
>>> from nltk.tokenize import RegexpTokenizer
>>> tokenizer = RegexpTokenizer(r'\w+|\$[\d\.]+|\S+')
>>> RegexpTokenizer(r"[A-Za-z']+").tokenize("Didn't like it. 10/10 graphics!")   # words only
```

Related ready-made subclasses: `WordPunctTokenizer` uses the regexp `\w+|[^\w\s]+`
(splits "$3.88" into '$', '3', '.', '88'); `WhitespaceTokenizer` splits on whitespace
(the docs say users should generally use `str.split()` instead).

## Which one to use in PixelPulse (observation)

- Build time (Python on the build machine): `sent_tokenize` + `word_tokenize` with `punkt_tab`.
- Browser (Pyodide): `word_tokenize` only works if the four punkt_tab files are in the virtual
  file system. `RegexpTokenizer` and `TweetTokenizer` work with no data files, which makes them
  the safe fallback for the live demo. See pyodide-notes.md.
- Do not pass word-tokenized or lowercased text to VADER. See vader.md.

## Sources

- https://www.nltk.org/api/nltk.tokenize.html
- https://www.nltk.org/api/nltk.tokenize.casual.html
- https://www.nltk.org/api/nltk.tokenize.regexp.html
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/tokenize/__init__.py
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/tokenize/punkt.py
- https://www.nltk.org/news.html
