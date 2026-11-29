---
name: git-workflow
description: "How every agent works with git in this repo: GitHub flow, one branch per change, small descriptive commits, PRs with Deploy Previews, no secrets, no force-push to shared branches, human approval for main. Use before committing, branching or opening a PR."
user-invocable: false
metadata:
  roster-id: S15
  owner: orchestrator
---

# Git workflow (S15)

**Owner:** `orchestrator` · **Used by:** `orchestrator`, `meta-agent`, `ux-designer`, `data-engineer`, `nltk-expert`, `spacy-expert`, `taxonomy-curator`, `pipeline-engineer`, `pyodide-engineer`, `frontend-engineer`, `eval-analyst`, `test-engineer`, `netlify-engineer`, `technical-writer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- GitHub flow: branch (`feat/...`, `fix/...`, `docs/...`) → small isolated commits → PR with summary + linked issue → review → merge → delete branch.
- Commit messages: imperative, describe why ("Place entity ruler before ner to stop SQL→ORG").
- Never commit: `data/raw/`, Kaggle tokens, `.env`, large binaries, generated `site/data/` (built by Netlify) unless orchestrator decides otherwise.
- Never force-push or rewrite history on shared branches.
- Merges to `main` need the human project lead's approval and green tests + Deploy Preview.
