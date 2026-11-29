# Knowledge base

One folder per agent in `.claude/agents/`. Each folder has an `INDEX.md` that
lists its notes and their official sources. Agents read their whole folder at
the start of every task (Step 0 in each agent prompt).

| Folder | Agent | Sources (official docs) |
|---|---|---|
| [orchestrator/](orchestrator/INDEX.md) | Atlas | code.claude.com (subagents, memory), GitHub Docs |
| [meta-agent/](meta-agent/INDEX.md) | Mirror | code.claude.com (subagents, skills) |
| [ux-designer/](ux-designer/INDEX.md) | Iris | Chart.js, W3C WCAG 2.2, Google style guide |
| [data-engineer/](data-engineer/INDEX.md) | Ledger | Kaggle, Kaggle CLI, pandas, Creative Commons |
| [nltk-expert/](nltk-expert/INDEX.md) | Professor Tally | nltk.org |
| [spacy-expert/](spacy-expert/INDEX.md) | Nova | spacy.io |
| [taxonomy-curator/](taxonomy-curator/INDEX.md) | Lexi | O*NET, ESCO, spacy.io |
| [pipeline-engineer/](pipeline-engineer/INDEX.md) | Forge | docs.python.org, python-jsonschema |
| [pyodide-engineer/](pyodide-engineer/INDEX.md) | Bridge | pyodide.org |
| [frontend-engineer/](frontend-engineer/INDEX.md) | Canvas | MDN, Chart.js, W3C |
| [eval-analyst/](eval-analyst/INDEX.md) | Verity | scikit-learn, spacy.io |
| [test-engineer/](test-engineer/INDEX.md) | Sentinel | pytest, Playwright |
| [netlify-engineer/](netlify-engineer/INDEX.md) | Harbor | docs.netlify.com |
| [technical-writer/](technical-writer/INDEX.md) | Quill | Google style guide, Creative Commons wiki |

Conventions: each note starts with its source URL; anything not from an
official page is marked **project rule** or **verified locally**. Notes were
fetched in Nov 2026 — `meta-agent` refreshes them when versions change.
