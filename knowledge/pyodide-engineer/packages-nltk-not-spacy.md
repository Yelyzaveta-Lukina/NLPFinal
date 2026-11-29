# Built-in packages relevant to us

Source: https://pyodide.org/en/stable/usage/packages-in-pyodide.html (version 314.0.8)

| Package | Built in? | Version |
|---|---|---|
| **nltk** | ✅ | **3.9.4** |
| regex | ✅ | 2026.3.32 |
| numpy | ✅ | 2.4.6 |
| pandas | ✅ | 3.0.2 |
| scikit-learn | ✅ | 1.8.0 |
| pydantic / pydantic_core | ✅ | 2.12.5 / 2.41.5 |
| micropip | ✅ | 0.11.1 |
| **spacy** | ❌ | — |
| thinc, blis, cymem, preshed, murmurhash, srsly, wasabi, catalogue, langcodes, weasel, typer | ❌ | — |

Open request to add spaCy: https://github.com/pyodide/pyodide-recipes/issues/179
(since 2020; only hand-built experimental wheels exist). Do not depend on it.

Version skew: build uses NLTK 3.10.x, browser uses 3.9.4. The APIs we use
(`word_tokenize`, `stopwords`, `FreqDist`, collocations) are identical. The
3.10 proxy-download guard doesn't matter in the browser because we never call
`nltk.download()` there.
