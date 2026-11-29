# Stopwords and corpus readers

Source: https://www.nltk.org/howto/corpus.html

## Stopwords corpus

```python
from nltk.corpus import stopwords
>>> stopwords.fileids()
['arabic', 'azerbaijani', 'bengali', 'danish', 'dutch', 'english', 'finnish', 'french', ...]
>>> sorted(stopwords.words('portuguese'))
['a', 'ao', 'aos', 'aquela', ...]
```

- Each language is one file id; `stopwords.words('english')` returns a list.
- Verified locally: the English list has **198** words. Convert to a `set` before
  filtering. It does **not** contain job-ad boilerplate ("experience", "team",
  "opportunity") — extend it per project (see `docs/02-nltk.md`).
- Requires the `stopwords` data package (~40 KB zip).

## Corpus reader basics

Every corpus is one or more files under a common root directory.

- `fileids()` — list the data files (`nltk.corpus.treebank.fileids()`).
- `words(fileids=None)` — flat list of word strings.
- `raw(fileids=None)` — unprocessed text as one `str`.

```python
>>> inaugural.words('1789-Washington.txt')
['Fellow', '-', 'Citizens', 'of', 'the', ...]
>>> inaugural.raw('1789-Washington.txt')
'Fellow-Citizens of the Senate ...'
```

Our job postings are not an NLTK corpus; we read them with pandas and pass
strings to the tokenizer. `PlaintextCorpusReader` is an option if postings are
ever stored as one `.txt` per posting.
