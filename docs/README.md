# Job Posting Skills Finder — Research Docs

Research context for the NLP final project and for the team of agents that will
build it. The app reads job postings and shows **the most in-demand skills,
common skill phrases, and the companies, locations and job titles mentioned**,
using **both NLTK and spaCy**, deployed on **Netlify**.

Research date: November 2026. Code snippets were run locally with spaCy 3.8.18,
`en_core_web_sm` 3.8.0, and NLTK 3.9.4 on Python 3.12 (the versions the build
uses — see `requirements.txt`); earlier checks also used NLTK 3.10.4 on Python 3.13.

## Index

| # | File | Topic |
|---|---|---|
| 1 | [01-use-case.md](01-use-case.md) | The use case: what the app does, who it's for, what users see, NLTK vs spaCy responsibilities |
| 2 | [02-nltk.md](02-nltk.md) | What NLTK does best: tokenizing, stopwords, skill frequency, collocations/bigrams |
| 3 | [03-spacy.md](03-spacy.md) | What spaCy does best: NER for companies/locations, EntityRuler & PhraseMatcher for skills/titles, lemmas, noun chunks, dependency parsing |
| 4 | [04-dataset.md](04-dataset.md) | Free public job postings dataset + skill/title vocabularies |
| 5 | [05-netlify-architecture.md](05-netlify-architecture.md) | What Netlify can/can't run (build-time Python, Functions, Pyodide) + recommended architecture |
| — | [expert-roster.md](expert-roster.md) | The 14 expert agents (orchestrator, meta, NLTK, spaCy, …) with job descriptions and shared skills |
| — | [agent-brains.md](agent-brains.md) | Each agent's persona, model (opus/sonnet/haiku), personality and knowledge folder |
| — | [agent-changelog.md](agent-changelog.md) | Log of changes to agents, skills and knowledge |

## The agent team

The roster is built as Claude Code project subagents in `.claude/agents/`, with
skills in `.claude/skills/` and official-doc knowledge in `knowledge/`. See
`CLAUDE.md` at the repo root.

## Key decisions (TL;DR for the agents)

1. **Division of labor.** spaCy *understands each posting* (EntityRuler for
   `SKILL`/`JOB_TITLE` placed **before** `ner`; NER for `ORG`/`GPE`; lemmas,
   noun chunks, dependency rules for required-vs-preferred). NLTK *does the
   corpus statistics* (tokenize, stopwords + job-ad boilerplate, `FreqDist`
   document frequency, `ConditionalFreqDist` skills per title, bigram/trigram
   collocations with likelihood ratio). NLTK collocations feed new candidate
   patterns back into spaCy's matcher.
2. **Dataset.** Kaggle *LinkedIn Job Postings (2023–2024)* by arshkon, CC BY-SA
   4.0, 124k postings with `title`, `description`, `location`, company info.
   Commit a **seeded ~3,000-posting sample** (gzip CSV) with attribution; never
   fetch the full 0.5 GB file in the build.
3. **Netlify reality.** Python runs **only at build time** (auto `pip install
   -r requirements.txt`). Functions = JS/TS/Go only (60 s, 1 GB, 6 MB). Pyodide
   runs **NLTK (built-in 3.9.4) but not spaCy**.
4. **Architecture.** Netlify build runs `pipeline/build.py` (spaCy + NLTK) →
   writes `site/data/*.json` → static dashboard. Optional "Analyze a posting"
   tab runs NLTK live in the browser via Pyodide, using the same skill/title
   pattern files spaCy used.

## Gotchas found during research

- `pip install en_core_web_sm` fails — install the model from its GitHub
  release wheel URL in `requirements.txt`.
- NLTK ≥ 3.8.2 needs `punkt_tab`, not `punkt`.
- NLTK is pinned to **3.9.4** (= Pyodide's version). English-only NLTK data is
  vendored in `nltk_data/` (~195 KB zips), so nothing is downloaded. (NLTK 3.10.x
  would also refuse downloads through an HTTP proxy.)
- Collocations: build bigrams **per sentence** (`from_documents`) and remove
  stopwords **after** pairing, or you get fake pairs like `('learning', 'project')`.
- `en_core_web_sm` lemmatizes `data` → `datum`; lemmatize only head words.
- Statistical NER labels skills as companies/people (`SQL`→ORG, `Docker`→PERSON,
  `Java`→PERSON). The EntityRuler must run before `ner`.
- spaCy splits `C#` and `CI/CD` into several tokens (`C++`, `.NET`, `Node.js`
  stay whole) — use token patterns for those skills.
- Job postings are full of EEO/legal boilerplate and duplicates across cities;
  filter both before counting.

## Suggested repo layout for the build phase

```text
data/postings_sample.csv.gz   data/README.md (source, license, sampling)
patterns/skills.jsonl         patterns/job_titles.jsonl
pipeline/build.py             pipeline/nlp_spacy.py   pipeline/nlp_nltk.py
site/index.html  site/app.js  site/data/*.json  site/nltk_data.zip
requirements.txt  runtime.txt  netlify.toml
tests/                        (pytest on small fixture postings)
```
