# Knowledge: nltk-expert

Read every file below before answering. Notes are taken from the official NLTK
documentation (nltk.org), fetched Nov 2026, plus checks we ran locally on NLTK 3.9.4 (Python 3.12, the pinned build version = Pyodide's) and 3.10.4.
Project context lives in `docs/02-nltk.md`.

| File | Topic | Source |
|---|---|---|
| [tokenizers.md](tokenizers.md) | `word_tokenize`, `sent_tokenize`, other tokenizers | https://www.nltk.org/api/nltk.tokenize.html |
| [stopwords-and-corpora.md](stopwords-and-corpora.md) | stopwords corpus, corpus reader methods | https://www.nltk.org/howto/corpus.html |
| [freqdist.md](freqdist.md) | `FreqDist` methods | https://www.nltk.org/api/nltk.probability.FreqDist.html |
| [collocations.md](collocations.md) | bigram/trigram finders, filters, association measures | https://www.nltk.org/howto/collocations.html |
| [vader.md](vader.md) | VADER sentiment (stretch feature) | https://www.nltk.org/howto/sentiment.html |
| [pyodide-notes.md](pyodide-notes.md) | NLTK in the browser: `loadPackage("nltk")`, shipping stopwords/punkt_tab/VADER as zips, MEMFS limits, load time and size, analyzer code | https://pyodide.org/en/stable/usage/loading-packages.html , https://pyodide.org/en/stable/usage/file-system.html , https://www.nltk.org/api/nltk.data.html |
| [data-downloads.md](data-downloads.md) | installing `nltk_data`, `NLTK_DATA` | https://www.nltk.org/data.html |
