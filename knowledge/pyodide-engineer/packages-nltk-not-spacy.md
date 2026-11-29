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

No version skew: the build pins `nltk==3.9.4`, the same version as Pyodide's
built-in package. In Pyodide, NLTK depends on `regex` (official
`pyodide-lock.json`); `loadPackage("nltk")` loads it automatically. Verified
locally: `import nltk` fails with `ModuleNotFoundError: No module named 'regex'`
if the NLTK wheel is copied in by hand. More detail:
`knowledge/nltk-expert/pyodide-notes.md`.
