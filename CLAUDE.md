# Job Posting Skills Finder — team guide for Claude

An NLP final project: a web app that reads job postings and shows the most
in-demand skills, common skill phrases, and the companies, locations and job
titles mentioned. It uses **NLTK and spaCy together** and is deployed **only
on Netlify**.

## Fixed architecture (do not change without the human lead)

- **Build time (Netlify build, Python 3.12):** `pipeline/build.py` runs spaCy
  (`en_core_web_sm`) and NLTK over `data/postings_sample.csv.gz` and writes
  static files to `site/data/*.json`.
- **Runtime (browser):** a static dashboard in `site/` reads those files.
  "Analyze your own posting" runs **NLTK in the browser with Pyodide** in a
  module Web Worker.
- **Never:** Netlify Functions, Edge Functions, servers, outside APIs, or spaCy
  in the browser (Pyodide can't run it). Python runs only in the build.

Pinned versions (do not change one side alone): `requirements.txt` —
`spacy==3.8.18`, `nltk==3.9.4` (= Pyodide's built-in NLTK), `pandas==3.0.*`,
`jsonschema==4.26.*`, `en_core_web_sm` 3.8.0 wheel. NLTK data is vendored
English-only in `nltk_data/` — never call `nltk.download()`.
Pyodide is pinned to `v314.0.8`.

Details: `docs/05-netlify-architecture.md`. Decisions: `docs/decisions.md`.

## The team (project subagents in `.claude/agents/`)

| Agent | Persona | Model | Ask it for |
|---|---|---|---|
| `orchestrator` | Atlas | opus | planning, delegation, decisions, phase sign-off |
| `meta-agent` | Mirror | opus | improving agents, skills, knowledge, models |
| `ux-designer` | Iris | sonnet | screens, flows, chart choices, UI copy |
| `data-engineer` | Ledger | sonnet | dataset download, cleaning, sample, license |
| `nltk-expert` | Professor Tally | opus | tokenizing, stopwords, FreqDist, collocations, NLTK in Pyodide |
| `spacy-expert` | Nova | opus | pipeline, EntityRuler/PhraseMatcher, NER, noun chunks, dependencies, displaCy |
| `taxonomy-curator` | Lexi | haiku | `patterns/` skill and job-title vocabularies |
| `pipeline-engineer` | Forge | sonnet | `pipeline/build.py`, JSON contract, schemas |
| `pyodide-engineer` | Bridge | sonnet | browser worker, Pyodide + NLTK loading |
| `frontend-engineer` | Canvas | sonnet | static HTML/CSS/JS dashboard and charts |
| `eval-analyst` | Verity | sonnet | gold set, precision/recall/F, error analysis |
| `test-engineer` | Sentinel | sonnet | pytest and Playwright tests |
| `netlify-engineer` | Harbor | sonnet | `netlify.toml`, requirements, deploys, budgets |
| `technical-writer` | Quill | sonnet | README, docs, report, attribution |

Roles and the skills matrix: `docs/expert-roster.md`. Models and personalities:
`docs/agent-brains.md`. Run the lead as the main session with
`claude --agent orchestrator`, or ask for any agent by name.

## How the team is wired

- **Skills** — `.claude/skills/<skill>/SKILL.md`: 19 team rule sets (S1–S19 in the
  roster), preloaded into each agent through its `skills:` frontmatter.
  They're background knowledge (`user-invocable: false`).
- **Knowledge** — `knowledge/<agent-name>/`: notes from official docs (nltk.org,
  spacy.io, pyodide.org, docs.netlify.com, MDN, …) with source links. **Every
  agent reads its `INDEX.md` and all listed files before answering** (Step 0 in
  each prompt) and starts its report with a "Knowledge read" line.
- **Research docs** — `docs/01-use-case.md` … `docs/05-netlify-architecture.md`.

## Rules for everyone (main session included)

1. Respect the fixed architecture above; flag anything that would break it.
2. Delegate domain work to the owning agent; write self-contained task messages
   (subagents start with a fresh context).
3. Verify before claiming: run code or cite the official doc; say "not verified" otherwise.
4. No secrets, tokens or personal data in git, logs or `site/`. `data/raw/` is never committed.
5. Data is CC BY-SA 4.0 (LinkedIn Job Postings 2023–2024 by arshkon, Kaggle); keep attribution.
6. Use GitHub flow; merges to `main` need the human lead's OK.
7. When agents, skills or knowledge change, update `docs/agent-brains.md` and
   `docs/agent-changelog.md` (owned by `meta-agent`).

## Key commands (once code exists)

```bash
pip install -r requirements.txt
python pipeline/build.py
pytest -q
python -m http.server -d site 8000
netlify build
```
