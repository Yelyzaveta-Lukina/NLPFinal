# Knowledge: pyodide-engineer

Read every file below before answering. Notes are taken from the official
Pyodide documentation (pyodide.org, docs version **314.0.8**), fetched Nov 2026.
Project context: `docs/05-netlify-architecture.md` §2.

| File | Topic | Source |
|---|---|---|
| [getting-started.md](getting-started.md) | CDN script, `loadPyodide`, JS↔Python | https://pyodide.org/en/stable/usage/quickstart.html |
| [loading-packages.md](loading-packages.md) | `loadPackage` vs `micropip`, what can be installed | https://pyodide.org/en/stable/usage/loading-packages.html |
| [packages-nltk-not-spacy.md](packages-nltk-not-spacy.md) | built-in package list: NLTK yes, spaCy no | https://pyodide.org/en/stable/usage/packages-in-pyodide.html |
| [web-worker.md](web-worker.md) | running Pyodide in a module Web Worker | https://pyodide.org/en/stable/usage/webworker.html |
| [files-and-nltk-data.md](files-and-nltk-data.md) | virtual FS, `unpackArchive`, shipping `nltk_data` | https://pyodide.org/en/stable/usage/accessing-files.html |
| [js-api.md](js-api.md) | exact JS API signatures | https://pyodide.org/en/stable/usage/api/js-api.html |
