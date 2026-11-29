---
name: netlify-build-deploy
description: "What Netlify can and cannot run for this project and how we configure it: build-time Python only (auto pip install of requirements.txt, PYTHON_VERSION), netlify.toml build/publish/headers, publish dir = site/, deploy previews, Netlify CLI, and the ban on Functions, Edge Functions, servers and outside APIs. Use for any deploy, config or architecture question."
user-invocable: false
metadata:
  roster-id: S13
  owner: netlify-engineer
---

# Netlify build and deploy (S13)

**Owner:** `netlify-engineer` · **Used by:** `orchestrator`, `pipeline-engineer`, `test-engineer`, `netlify-engineer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- **Netlify only.** Python runs only in the build. Netlify Functions are JS/TS/Go (no Python); Edge Functions are JS/TS; Netlify Server is Node-only Early Access. None are used.
- `requirements.txt` in the base directory → automatic `pip install`. Python via `PYTHON_VERSION = "3.12"` (or `runtime.txt` "3.12", no trailing newline).
- `netlify.toml`: `command = "python pipeline/build.py"`, `publish = "site"`; it overrides UI settings.
- Only `site/` is deployed: data JSON, patterns, `nltk_data.zip`, HTML/JS must all be copied there by the build.
- Headers: security headers on `/*`; `Cache-Control: public, max-age=3600` on `/data/*`.
- Every PR gets a Deploy Preview; tests run against it before merge. Local check: `netlify build` (or `npx netlify-cli build`).
- Build logs may be public: no secrets or raw postings in output.
- References: `knowledge/netlify-engineer/`, `docs/05-netlify-architecture.md`.
