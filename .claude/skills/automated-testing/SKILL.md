---
name: automated-testing
description: "Testing conventions: pytest with session-scoped spaCy fixture and small fixture postings, schema checks for site/data, Playwright browser tests for the dashboard and Pyodide analyzer (long ready timeout), and Deploy Preview smoke tests. Use when writing, running or fixing tests."
user-invocable: false
metadata:
  roster-id: S12
  owner: test-engineer
---

# Automated testing (S12)

**Owner:** `test-engineer` · **Used by:** `nltk-expert`, `spacy-expert`, `pipeline-engineer`, `pyodide-engineer`, `frontend-engineer`, `test-engineer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- `pytest -q` must pass before any PR. Tests live in `tests/`; fixtures in `tests/fixtures/`.
- `nlp` fixture is `scope="session"` in `tests/conftest.py` (model load is slow).
- Each NLP rule gets a regression test (e.g. "SQL" → SKILL not ORG; `C#` matched).
- Build test: run `build.py` on 20 fixture postings into `tmp_path`; validate every file against `schemas/`; assert no NaN, no emails/phones, size < 1 MB.
- Browser: Playwright (`page` fixture, `get_by_role`, `expect(...).to_be_visible(timeout=60_000)` for Pyodide ready). Serve with `python -m http.server -d site`.
- Use the preinstalled Chromium; don't reinstall browsers; tracing off unless debugging.
- Never skip, delete or weaken a failing test to get green — report to the owner.
- References: `knowledge/test-engineer/`.
