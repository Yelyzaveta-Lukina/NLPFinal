# Expert Roster — Job Posting Skills Finder

The team of expert agents needed to **design, build, test and deploy** the app.

**Fixed decisions this roster is built around:**
- **Everything runs on Netlify.** No outside servers, no external APIs.
- **Build time (Netlify build, Python):** NLTK and spaCy process the job postings
  dataset and save the results as static files (`site/data/*.json`).
- **Runtime (browser):** a static dashboard reads those files. NLTK also runs
  live in the browser through **Pyodide** for the "analyze your own posting"
  feature.
- No Netlify Functions, no Edge Functions, no database, no login. None of
  them is needed, and Netlify Functions can't run Python anyway (see
  [05-netlify-architecture.md](05-netlify-architecture.md)).

> Note on wording: the decision message said "review dataset" and "analyze
> your own review". This project uses **job postings**
> ([04-dataset.md](04-dataset.md)), so this roster says "posting" throughout.
> The roles don't change either way.

---

## 1. The roster (14 agents)

| # | Agent | ID | One-line job description |
|---|---|---|---|
| 1 | **Orchestrator** | `orchestrator` | Leads the project: breaks the work into tasks, assigns them to agents, tracks progress, settles conflicts and signs off each phase. |
| 2 | **Meta Agent** | `meta` | Designs and improves the team itself: writes each agent's prompt and skills, sets the handoff rules, and reviews how well the agents work. |
| 3 | **Product & UX Designer** | `ux` | Defines the dashboard screens, user flows and chart choices for the five core views and the live analyzer. |
| 4 | **Data Engineer** | `data` | Gets the Kaggle dataset once, then cleans, removes duplicates, scrubs personal data from, samples (seeded) and documents the committed sample and its license. |
| 5 | **NLTK Expert** ⭐ | `nltk` | Owns all NLTK work: tokenizing, stopwords and filler-text filters, skill frequency, collocations, the `nltk_data` files, and the same code running in Pyodide. |
| 6 | **spaCy Expert** ⭐ | `spacy` | Owns all spaCy work: the pipeline, EntityRuler/PhraseMatcher for skills and titles, NER for companies and locations, lemmas, noun chunks, and required-vs-preferred rules. |
| 7 | **Skills Taxonomy Curator** | `taxonomy` | Builds and maintains the skill and job-title lists (O*NET seed, aliases, confirmed NLTK phrases) as pattern JSONL shared by spaCy and the browser. |
| 8 | **Build Pipeline Engineer** | `pipeline` | Writes `pipeline/build.py`, which runs NLTK and spaCy together at build time and writes the versioned JSON data contract. |
| 9 | **Pyodide Engineer** | `pyodide` | Makes NLTK run in the browser: loading Pyodide in a Web Worker, packaging `nltk_data`, and the live "analyze your own posting" feature. |
| 10 | **Frontend Engineer** | `frontend` | Builds the static HTML/CSS/JS dashboard and charts that read `site/data/*.json` and show live analyzer results. |
| 11 | **NLP Evaluation Analyst** | `eval` | Measures quality: builds a small hand-labelled reference set, reports precision/recall for skills, companies, locations and titles, and runs error analysis. |
| 12 | **Test Engineer** | `test` | Writes and runs automated tests: pytest for the pipeline, checks for the JSON contract, and Playwright browser tests for the dashboard and Pyodide. |
| 13 | **Netlify Deployment Engineer** | `netlify` | Owns `netlify.toml`, `requirements.txt`, `runtime.txt`, the build cache, deploy previews and production deploys, and guards the "Netlify only" rule. |
| 14 | **Technical Writer** | `writer` | Writes the README, architecture docs, data attribution, user help text and the final project report and presentation. |

⭐ = required by the project brief.

**Roles left out on purpose** (a static site, a Python build step and Pyodide
don't need them): backend/API engineer, database administrator, DevOps or
cloud infrastructure engineer, auth/security engineer, ML training engineer.
We use pretrained `en_core_web_sm` plus rules, so nothing is trained. Their few
relevant duties are folded in: security headers → `netlify`, data privacy →
`data`.

---

## 2. Skills and which agents share them

Each skill is defined once. **Used by** lists every agent that needs it; the
first agent listed **owns** the skill (sets the standard and reviews others' work).

### S1. Python engineering
Python 3.12, type hints, packaging, virtual environments, readable modules.
**Used by:** `pipeline`, `nltk`, `spacy`, `data`, `taxonomy`, `eval`, `test`, `pyodide`

### S2. NLTK
`word_tokenize`/`punkt_tab`, `stopwords`, `MWETokenizer`, `FreqDist`,
`ConditionalFreqDist`, bigram/trigram collocation finders and measures
(likelihood ratio, PMI), managing the vendored `nltk_data`, and the
`nltk==3.9.4` pin shared by the build and Pyodide.
**Used by:** `nltk`, `pyodide`, `pipeline`, `eval`

### S3. spaCy
Loading `en_core_web_sm` from its wheel URL, `nlp.pipe` batching, EntityRuler
placed before `ner`, PhraseMatcher (`attr="LOWER"`), token patterns,
`filter_spans`, NER labels (`ORG`/`GPE`/`LOC`), lemmas, noun chunks, the
dependency parse and DependencyMatcher, custom extensions.
**Used by:** `spacy`, `taxonomy`, `pipeline`, `eval`

### S4. Text cleaning and normalization
Stripping HTML and URLs, normalizing whitespace and Unicode, filtering EEO
and other filler text, removing duplicates, case and alias normalization.
**Used by:** `data`, `nltk`, `spacy`, `pyodide`

### S5. Skill and job-title vocabularies (patterns)
EntityRuler JSONL format, canonical IDs and aliases, O*NET/ESCO seeding,
promoting NLTK collocation candidates to patterns, one shared source of
truth in `patterns/*.jsonl`.
**Used by:** `taxonomy`, `spacy`, `nltk`, `pyodide`, `eval`

### S6. Dataset handling and licensing
pandas, the Kaggle CLI (one-time, local), seeded sampling, gzip CSV, CC BY-SA
4.0 attribution and share-alike, scrubbing personal data (emails, phone numbers).
**Used by:** `data`, `eval`, `writer`

### S7. Static JSON data contract
Designing and versioning the schema of `site/data/*.json` (top skills,
phrases, companies, locations, titles, skills-by-title, required vs preferred),
keeping file sizes small, and checking it with JSON Schema.
**Used by:** `pipeline`, `frontend`, `pyodide`, `nltk`, `spacy`, `test`

### S8. Pyodide / WebAssembly
`loadPyodide` from the pinned CDN version, `loadPackage("nltk")`,
`unpackArchive` for `nltk_data.zip`, running in a Web Worker, passing data
between Python and JS, load-time and memory limits, knowing spaCy can't run here.
**Used by:** `pyodide`, `nltk`, `frontend`, `test`

### S9. Static frontend
Semantic HTML, CSS, vanilla JavaScript (or a light bundler), fetching
static JSON, accessibility (WCAG AA), responsive layout, loading and error states.
**Used by:** `frontend`, `ux`, `pyodide`

### S10. Data visualization
Choosing the right chart (ranked bars for skills, phrase lists, maps or bars
for locations), Chart.js or D3, readable labels, colorblind-safe palettes,
showing the data source and sample size.
**Used by:** `ux`, `frontend`, `eval`, `writer`

### S11. NLP evaluation
Building a hand-labelled reference set (~100 postings), precision/recall/F1,
comparing NER output with dataset columns (`company_name`, `location`),
error analysis, comparing collocation measures.
**Used by:** `eval`, `spacy`, `nltk`, `taxonomy`

### S12. Automated testing
pytest with small fixture postings, snapshot tests of the JSON outputs, and
Playwright browser tests of the dashboard and the Pyodide analyzer (with a
timeout for Pyodide's first load).
**Used by:** `test`, `pipeline`, `nltk`, `spacy`, `frontend`, `pyodide`

### S13. Netlify build and deploy
`netlify.toml` (build command, publish dir, environment, headers),
automatic `pip install -r requirements.txt`, `PYTHON_VERSION`/`runtime.txt`,
the dependency cache, build time limits, deploy previews, `netlify-cli build`
for local runs, and knowing Netlify Functions can't run Python.
**Used by:** `netlify`, `pipeline`, `orchestrator`, `test`

### S14. Performance budgets
Keeping the build under a few minutes (spaCy runs at ~37 postings/s), keeping
the JSON payload small, keeping Pyodide's first load short, and caching headers.
**Used by:** `netlify`, `pipeline`, `pyodide`, `frontend`

### S15. Git and GitHub workflow
Branches, small PRs, code review, clear commit messages, merging to `main`.
**Used by:** `orchestrator`, every agent

### S16. Technical writing
Clear docs, README, inline docstrings, final report, slides, user help text.
**Used by:** `writer`, `orchestrator`, `meta`, `ux`, `eval`

### S17. Project planning and coordination
Breaking work into tasks, ordering tasks by dependency, defining "done" for
each phase, tracking risks, deciding when the team disagrees.
**Used by:** `orchestrator`, `meta`

### S18. Agent design
Writing agent prompts, skill files and tool permissions, defining handoff
formats, scoring agent output, and improving prompts from mistakes.
**Used by:** `meta`, `orchestrator`

### S19. Product and UX thinking
User needs for job seekers and students, user flows, wireframes, wording
of UI text, keeping scope within the five core views plus the analyzer.
**Used by:** `ux`, `frontend`, `orchestrator`, `writer`

---

## 3. Skills matrix

● = owns the skill · ○ = uses it

| Skill | orch | meta | ux | data | nltk | spacy | tax | pipe | pyo | front | eval | test | netl | writ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 Python |  |  |  | ○ | ○ | ○ | ○ | ● | ○ |  | ○ | ○ |  |  |
| S2 NLTK |  |  |  |  | ● |  |  | ○ | ○ |  | ○ |  |  |  |
| S3 spaCy |  |  |  |  |  | ● | ○ | ○ |  |  | ○ |  |  |  |
| S4 Text cleaning |  |  |  | ● | ○ | ○ |  |  | ○ |  |  |  |  |  |
| S5 Patterns/vocab |  |  |  |  | ○ | ○ | ● |  | ○ |  | ○ |  |  |  |
| S6 Dataset & license |  |  |  | ● |  |  |  |  |  |  | ○ |  |  | ○ |
| S7 JSON contract |  |  |  |  | ○ | ○ |  | ● | ○ | ○ |  | ○ |  |  |
| S8 Pyodide |  |  |  |  | ○ |  |  |  | ● | ○ |  | ○ |  |  |
| S9 Static frontend |  |  | ○ |  |  |  |  |  | ○ | ● |  |  |  |  |
| S10 Data viz |  |  | ● |  |  |  |  |  |  | ○ | ○ |  |  | ○ |
| S11 NLP evaluation |  |  |  |  | ○ | ○ | ○ |  |  |  | ● |  |  |  |
| S12 Testing |  |  |  |  | ○ | ○ |  | ○ | ○ | ○ |  | ● |  |  |
| S13 Netlify | ○ |  |  |  |  |  |  | ○ |  |  |  | ○ | ● |  |
| S14 Performance |  |  |  |  |  |  |  | ○ | ○ | ○ |  |  | ● |  |
| S15 Git workflow | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| S16 Writing | ○ | ○ | ○ |  |  |  |  |  |  |  | ○ |  |  | ● |
| S17 Planning | ● | ○ |  |  |  |  |  |  |  |  |  |  |  |  |
| S18 Agent design | ○ | ● |  |  |  |  |  |  |  |  |  |  |  |  |
| S19 Product/UX | ○ |  | ● |  |  |  |  |  |  | ○ |  |  |  | ○ |

Note: `orchestrator` uses S13 at the planning level only: it rejects any task
that would add a server or an external API.

---

## 4. Who works in each phase

| Phase | Lead | Contributors | Exit criteria |
|---|---|---|---|
| **Design** | `orchestrator` | `meta` (team setup), `ux` (screens), `pipeline` (JSON contract draft), `netlify` (constraint check), `data` (dataset plan) | Approved wireframes, JSON contract v1, task plan |
| **Build — data and NLP** | `pipeline` | `data`, `nltk`, `spacy`, `taxonomy` | `build.py` produces all JSON files locally from the sample |
| **Build — site and browser** | `frontend` | `ux`, `pyodide`, `nltk` | Dashboard renders real JSON; analyzer works on pasted text |
| **Test and evaluate** | `test` | `eval`, `nltk`, `spacy`, `pyodide`, `frontend` | All tests pass; quality report with precision/recall numbers |
| **Deploy** | `netlify` | `pipeline`, `test`, `orchestrator` | Netlify build passes, deploy preview checked, production URL live |
| **Document and present** | `writer` | `eval`, `ux`, `orchestrator` | README, report, attribution, slides |
| **Retrospective (continuous)** | `meta` | `orchestrator` | Agent prompts and skills updated from what went wrong |

## 5. Key handoffs

- `data` → `nltk`, `spacy`: `data/postings_sample.csv.gz` plus the cleaning rules.
- `nltk` → `taxonomy`: ranked collocation candidates → `taxonomy` confirms them → `spacy` patterns.
- `taxonomy` → `spacy`, `pyodide`: `patterns/skills.jsonl`, `patterns/job_titles.jsonl` (the same files at build time and in the browser).
- `nltk`, `spacy` → `pipeline`: functions with fixed inputs and outputs → `pipeline` writes the JSON contract.
- `pipeline` → `frontend`, `test`: `site/data/*.json` plus its JSON Schema.
- `nltk` → `pyodide`: browser-safe NLTK module (no downloads; uses the shipped `nltk_data.zip`).
- `eval` → `spacy`, `taxonomy`, `nltk`: error lists that drive pattern and filter fixes.
- `test`, `eval` → `netlify` → `orchestrator`: green build plus quality report → go/no-go for production.
