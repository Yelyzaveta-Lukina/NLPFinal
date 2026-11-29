# Vendored NLTK data (English only)

The build (`pipeline/build.py`) and the browser analyzer (Pyodide) both load
NLTK data from this folder, so nothing is downloaded at build time or in the
browser. NLTK reads the zip files directly (`nltk.data.find` searches zip
archives — https://www.nltk.org/api/nltk.data.html).

| File | Contents | Source package | Provenance / license |
|---|---|---|---|
| `corpora/stopwords.zip` | `stopwords/english` (198 words) + `README` | `stopwords` | Lists from PostgreSQL's Snowball stopwords (see README inside); NLTK's index states no license |
| `tokenizers/punkt_tab.zip` | `punkt_tab/english/` + `README` | `punkt_tab` | Punkt models by Jan Strunk / Tibor Kiss, English trained on Penn Treebank WSJ (see README inside); NLTK's index states no license |
| `sentiment/vader_lexicon.zip` | unchanged copy | `vader_lexicon` | MIT License (per NLTK's data index) |

Source of all packages: https://www.nltk.org/nltk_data/ (index:
https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/index.xml), downloaded
Nov 2026. The stopwords and punkt_tab zips were repackaged to keep English only
(punkt_tab is 4.3 MB for all languages, 0.1 MB for English).

Use:

```python
import nltk
nltk.data.path[:] = ["/abs/path/to/nltk_data"]   # replace, not insert: an unzipped ~/nltk_data would otherwise win
```

The build copies this folder into `site/nltk_data.zip` for the browser.
Verified in CPython with NLTK 3.9.4 (Python 3.12) and 3.10.4 (Python 3.13): stopwords,
`word_tokenize`, `FreqDist`, collocations and VADER all load from these zips alone.
Verified inside Pyodide 314.0.8 in headless Chromium (Nov 2026) with a self-hosted copy of the official release (the CDN was blocked in our sandbox): `tests/test_site.py::test_analyzer_real_pyodide`.
