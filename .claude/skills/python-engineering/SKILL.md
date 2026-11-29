---
name: python-engineering
description: "Python 3.12 coding standards for this repo: module layout, type hints, pure functions, deterministic output, venv and requirements pinning. Use when writing or reviewing any Python in pipeline/, tests/ or the Pyodide analyzer."
user-invocable: false
metadata:
  roster-id: S1
  owner: pipeline-engineer
---

# Python engineering (S1)

**Owner:** `pipeline-engineer` · **Used by:** `data-engineer`, `nltk-expert`, `spacy-expert`, `taxonomy-curator`, `pipeline-engineer`, `pyodide-engineer`, `eval-analyst`, `test-engineer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Target **Python 3.12** (Netlify `PYTHON_VERSION`); code must also run on 3.13 locally.
- Layout: `pipeline/` (build code), `analyzer/` (browser-safe Python for Pyodide), `tests/`.
- Small pure functions with type hints and docstrings; I/O only at the edges (`build.py`).
- Deterministic output: sort collections, fixed seeds, no wall-clock values in data except `meta.json.generated_at`.
- Dependencies only via the root `requirements.txt` (`spacy==3.8.18`, `nltk==3.9.4` to match Pyodide, `pandas==3.0.*`, `jsonschema==4.26.*`, model wheel URL). No new dependency or version change without orchestrator approval.
- Never download at runtime: `nltk_data/` is vendored, the spaCy model comes from its wheel URL.
- Fail loudly: raise, and let `build.py` exit non-zero.
- Format with `ruff format`-compatible style; keep functions under ~40 lines.
