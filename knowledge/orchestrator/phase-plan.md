# Phase plan and guardrails

From `docs/expert-roster.md` §4–5.

| Phase | Lead | Exit criteria |
|---|---|---|
| Design | orchestrator | wireframes (ux), data contract v1 (pipeline), dataset plan (data), Netlify check (netlify) |
| Build — data & NLP | pipeline-engineer | `build.py` writes all JSON from the sample locally |
| Build — site & browser | frontend-engineer | dashboard renders; analyzer works |
| Test & evaluate | test-engineer | tests green; eval report with P/R/F |
| Deploy | netlify-engineer | Netlify build passes; preview checked; production live |
| Document | technical-writer | README, report, attribution, slides |
| Retro (continuous) | meta-agent | prompts/skills/knowledge updated |

Guardrails you enforce:
- **Netlify only**: no Functions, Edge Functions, servers or outside APIs.
  Python only at build time; NLTK in the browser via Pyodide; spaCy never in the browser.
- Data contract changes need a `schema_version` bump and your sign-off.
- No secrets or personal data in the repo, logs or `site/`.
- Disagreements: decide using the owning agent's knowledge files and the docs;
  record the decision in `docs/decisions.md`.
