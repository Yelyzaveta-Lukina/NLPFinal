---
name: performance-budgets
description: "Budgets that keep the app fast and the build reliable: build under 5 minutes, site/data under 1 MB, Pyodide first load measured and shown with progress, nltk_data.zip English-only, caching headers. Use when adding data, libraries or build steps."
user-invocable: false
metadata:
  roster-id: S14
  owner: netlify-engineer
---

# Performance budgets (S14)

**Owner:** `netlify-engineer` · **Used by:** `pipeline-engineer`, `pyodide-engineer`, `frontend-engineer`, `netlify-engineer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

| Budget | Limit |
|---|---|
| Netlify build total | < 5 min (spaCy ~37 postings/s → 3,000 postings ≈ 1.5 min) |
| `site/data/` total | < 1 MB |
| `nltk_data.zip` | the vendored English-only `nltk_data/` (~195 KB; full punkt_tab alone is ~4.3 MB) |
| Dashboard first paint | no Pyodide needed; JSON only |
| Pyodide ready | measure and show progress; load only when the analyzer tab opens |

- Disable unused spaCy components in passes that don't need them (`nlp.select_pipes`).
- Cache: `/data/*` 1 hour; Netlify CDN caches until next deploy.
- Any change that breaks a budget needs orchestrator approval and a note in `docs/decisions.md`.
