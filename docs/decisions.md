# Decision log

Owned by `orchestrator`. One row per decision.

| Date | Decision | Why | Owner |
|---|---|---|---|
| 2026-11-29 | Everything runs on Netlify: NLTK + spaCy at build time → static JSON; NLTK live in the browser via Pyodide | Netlify Functions can't run Python; Pyodide can't run spaCy | human lead |
