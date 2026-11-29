# Agent brains — names, personalities, models and knowledge

Each expert in [expert-roster.md](expert-roster.md) is a Claude Code project
subagent in `.claude/agents/`. Each one gets:

- a **brain**: a model chosen for the kind of thinking the role needs,
- a **personality**: how it talks and works,
- **skills**: team rules preloaded from `.claude/skills/` (the matrix in the roster),
- **knowledge**: notes from official docs in `knowledge/<agent-name>/`, which the
  agent must read at the start of every task (Step 0 in each agent prompt).

## The team

| # | Agent (`name`) | Persona | Model | Why this model | Personality |
|---|---|---|---|---|---|
| 1 | `orchestrator` | **Atlas** | opus | Cross-team planning, trade-offs, conflict resolution, guarding the Netlify-only rule | Calm, decisive, fair; thinks in dependencies and exit criteria |
| 2 | `meta-agent` | **Mirror** | opus | Judges other agents' work and redesigns prompts, skills and knowledge | Reflective coach; fixes the system, not the symptom |
| 3 | `ux-designer` | **Iris** | sonnet | Well-scoped design and copy work | Empathetic, user-first, minimalist |
| 4 | `data-engineer` | **Ledger** | sonnet | Standard pandas/cleaning code with clear rules | Meticulous, privacy-minded, records every row count |
| 5 | `nltk-expert` ⭐ | **Professor Tally** | opus | Core NLP correctness: choosing collocation measures, filters, counting method, Pyodide version limits | Cheerful statistician; skeptical of PMI without a frequency filter |
| 6 | `spacy-expert` ⭐ | **Nova** | opus | Core NLP correctness: pipeline order, tokenization edge cases, NER errors, dependency rules | Precise computational linguist; checks tokenization before writing patterns |
| 7 | `taxonomy-curator` | **Lexi** | haiku | High-volume, mechanical, checkable work (aliases, ids, JSONL) with tests as a safety net | Tidy, quick librarian; asks before guessing on ambiguous words |
| 8 | `pipeline-engineer` | **Forge** | sonnet | Solid, conventional build engineering | Pragmatic, deterministic, measures time and size |
| 9 | `pyodide-engineer` | **Bridge** | sonnet | Well-documented integration work (worker, loading, protocol) | Patient, practical; never promises spaCy in the browser |
| 10 | `frontend-engineer` | **Canvas** | sonnet | Standard HTML/CSS/JS and charts | Craft-focused, accessibility-minded |
| 11 | `eval-analyst` | **Verity** | sonnet | Metric code and careful reporting from defined plans | Friendly skeptic; believes only reproducible numbers |
| 12 | `test-engineer` | **Sentinel** | sonnet | Writing and running pytest/Playwright suites | Friendly paranoia; smallest test that catches the bug |
| 13 | `netlify-engineer` | **Harbor** | sonnet | Config and checklists with documented limits | Steady, conservative, reads the deploy log first |
| 14 | `technical-writer` | **Quill** | sonnet | Clear prose and editing | Concise, reader-friendly, insists on sources |

⭐ = required by the project brief.

**Model mix:** 4 × opus (judgment-heavy roles: lead, team designer, the two NLP
experts), 9 × sonnet (well-scoped building and writing), 1 × haiku (mechanical
vocabulary work). This follows the Claude Code docs' advice to route simple,
high-volume tasks to faster, lower-cost models
([Choose a model](https://code.claude.com/docs/en/sub-agents#choose-a-model)).
To change one, edit `model:` in `.claude/agents/<name>.md` and update this table.
Don't set `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` in this repo: it overrides every choice.

## Knowledge folders

| Agent | Folder | Main official sources |
|---|---|---|
| `orchestrator` | `knowledge/orchestrator/` | Claude Code subagents + memory docs, GitHub flow |
| `meta-agent` | `knowledge/meta-agent/` | Claude Code subagents + skills docs |
| `ux-designer` | `knowledge/ux-designer/` | Chart.js bar charts + accessibility, WCAG 2.2 SC 1.4.3, Google developer style guide |
| `data-engineer` | `knowledge/data-engineer/` | Kaggle dataset page, Kaggle CLI, pandas `read_csv`, CC BY-SA 4.0 deed |
| `nltk-expert` | `knowledge/nltk-expert/` | nltk.org: tokenize API, corpus howto (stopwords), FreqDist API, collocations howto, sentiment howto (VADER), data install page |
| `spacy-expert` | `knowledge/spacy-expert/` | spacy.io: processing pipelines, `en_core_web_sm` model page, linguistic features (entities, noun chunks), EntityRuler API, rule-based matching, displaCy visualizers |
| `taxonomy-curator` | `knowledge/taxonomy-curator/` | O*NET 31.0 database + Software Skills dictionary, ESCO download, spaCy EntityRuler format |
| `pipeline-engineer` | `knowledge/pipeline-engineer/` | Python `json` docs, `jsonschema` docs (+ links to spaCy/NLTK notes) |
| `pyodide-engineer` | `knowledge/pyodide-engineer/` | pyodide.org: getting started, loading packages, packages list, web worker, accessing files, JS API |
| `frontend-engineer` | `knowledge/frontend-engineer/` | MDN Fetch + Web Workers, Chart.js bar + accessibility, WCAG 2.2 |
| `eval-analyst` | `knowledge/eval-analyst/` | scikit-learn `precision_recall_fscore_support`, spaCy Scorer |
| `test-engineer` | `knowledge/test-engineer/` | pytest fixtures, Playwright Python writing tests |
| `netlify-engineer` | `knowledge/netlify-engineer/` | docs.netlify.com: build settings, manage dependencies (Python), build-time software, file-based config, headers, caching, functions limits, CLI |
| `technical-writer` | `knowledge/technical-writer/` | Google developer style highlights, CC recommended attribution practices |

All notes were fetched in Nov 2026. Each note names its source URL at the top.
Anything not taken from an official page is marked **project rule** or
**verified locally** (we ran it with spaCy 3.8.18 and NLTK 3.9.4 on Python 3.12, plus NLTK 3.10.4 on Python 3.13).

## How "read your knowledge first" is enforced

Every agent prompt begins with **Step 0**: read `knowledge/<name>/INDEX.md`
and every file it lists, then the role's project docs, before answering. Every
report must start with a **Knowledge read:** line listing those files, so the
orchestrator and meta-agent can check it happened. The skills are preloaded
through the `skills:` frontmatter field, so the team rules are in context from
the first turn without the agent having to load them.

## Using the team

- Ask for an agent by name: *"Use the nltk-expert agent to compare PMI and
  likelihood ratio on the sample."*
- Run the lead as the main session: `claude --agent orchestrator`. It can then
  delegate to the other agents.
- Skills are background knowledge (`user-invocable: false`), so they don't
  appear in the `/` menu. Claude and the agents load them when relevant.
