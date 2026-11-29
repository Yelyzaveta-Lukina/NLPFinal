# 05 — Netlify: what it can and cannot run, and the recommended architecture

> **Bottom line:** Netlify **can run Python only at build time.** Its serverless
> Functions run **JavaScript/TypeScript or Go** — not Python. In the browser,
> **Pyodide can run NLTK but not spaCy.** So spaCy must run during the build,
> and the deployed site is static files (HTML/JS + precomputed JSON), with an
> optional in-browser NLTK live analyzer.

Researched against docs.netlify.com and pyodide.org, Nov 2026.

---

## 1. What Netlify can run

### 1.1 Build time — ✅ Python works

- Build image: **Ubuntu 24.04 (Noble)**. Python is preinstalled; set the version
  with the `PYTHON_VERSION` env var, a `runtime.txt` (`3.12` — version only, no
  trailing newline), or a `Pipfile`.
- If the base directory has a `requirements.txt`, Netlify **automatically runs
  `pip install`** before the build command (Pipenv is also supported;
  `requirements.txt` wins if both exist). Dependencies are cached between builds.
- The build command can be anything: `python pipeline/build.py && ...`.
- ⇒ spaCy + `en_core_web_sm` (via the wheel URL in `requirements.txt`, see
  [03-spacy.md](03-spacy.md)) and NLTK can run on the dataset sample during each
  deploy and write JSON into the publish folder.
- Build time limit: Netlify builds are time-boxed (historically **15 minutes**
  by default; *verify in the team's plan settings*). Our measured spaCy speed
  (~37 postings/s) puts 3,000 postings at ~1.5 min — well within budget.
- Node 24 is the default Node version (only needed if we add a JS bundler).

### 1.2 Netlify Functions — ❌ no Python

- Supported languages: **TypeScript/JavaScript and Go** (docs "Get started with
  functions"; Netlify Support Forum confirms Python is not supported).
- Limits (docs "Configuration for functions"): **1024 MB** memory default
  (configurable), **60 s** synchronous execution limit, **15 min** background
  function limit, **6 MB** buffered request/response payload; scheduled
  functions **30 s**.
- A JS function *could* load Pyodide in Node and run NLTK, but cold-starting a
  WebAssembly Python interpreter per request is slow and still cannot run
  spaCy. Not worth it.

### 1.3 Edge Functions — ❌ no Python

Edge Functions run TypeScript/JavaScript on Deno at the CDN edge with tight CPU
limits; no Python, no spaCy. Not useful here.

### 1.4 "Netlify Server" — ❌ Node only, Early Access

Netlify's docs now list **Netlify Server: "Run a long-lived Node.js backend"**,
marked **Early Access** ("functionality is limited and subject to change"). It
is Node.js, not Python — and early-access features are a risk for a graded
deadline. Do not depend on it.

### 1.5 What we must NOT do

- Host a Python API elsewhere (Render, Railway, Hugging Face Spaces) and call it
  from Netlify — violates the "deployed on Netlify" requirement unless the
  instructor allows it. Mention it only as "future work".
- Download the full Kaggle dataset during the build (needs credentials, ~0.5 GB).

## 2. Running Python in the browser — Pyodide

- Current Pyodide (docs version **314.0.8** — Pyodide moved to Python-version-based
  numbering) loads from the CDN:
  `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.js`. Netlify just
  serves the static page; all Python runs in the user's browser (WebAssembly).
- Package check against the official "Packages built in Pyodide" table:

| Package | In Pyodide? |
|---|---|
| **nltk** | ✅ **3.9.4** (built-in: `await pyodide.loadPackage("nltk")`) |
| numpy, pandas, regex, scikit-learn, pydantic, tqdm, joblib, click | ✅ |
| **spacy** | ❌ not built |
| thinc, blis, cymem, preshed, murmurhash, srsly, wasabi, catalogue, langcodes, weasel, typer | ❌ not built |

- spaCy cannot be `micropip.install`ed: micropip only installs pure-Python
  wheels or wheels compiled for Pyodide, and spaCy's core deps are C/Cython. The
  open request (pyodide/pyodide-recipes#179, since 2020) shows people building
  custom wheels by hand (e.g. `cython-blis` with `BLIS_ARCH=generic`) and a
  community `spacy-wasm` demo — **experimental, unmaintained against current
  Pyodide; do not rely on it.**
- NLTK in Pyodide needs its data files present in the virtual filesystem —
  `nltk.download()` will not work normally in the browser. Ship
  `stopwords` and `punkt_tab/english` as a small zip in the site and unpack:

```js
const pyodide = await loadPyodide();
await pyodide.loadPackage("nltk");
const buf = await (await fetch("/nltk_data.zip")).arrayBuffer();
pyodide.unpackArchive(buf, "zip", { extractDir: "/home/pyodide/nltk_data" });
await pyodide.runPythonAsync(`
import nltk; nltk.data.path.insert(0, "/home/pyodide/nltk_data")
`);
```

- Cost: first load downloads several MB (interpreter + NLTK) and takes a few
  seconds; cache it and show a loading state. Run it in a **module** Web Worker
  (`new Worker(url, { type: "module" })`) so the UI doesn't freeze — current
  Pyodide no longer supports classic `importScripts()` workers.
- Version note: build uses NLTK 3.10.x, browser uses 3.9.4 — the APIs we use
  (`word_tokenize`, `stopwords`, `FreqDist`, collocations) are the same. Pin
  `nltk==3.9.4` in `requirements.txt` too if the team wants identical output.

## 3. Recommended architecture

**Static site + build-time NLP pipeline + optional in-browser NLTK analyzer.**

```text
                    ┌──────────────── Netlify build (Ubuntu, Python 3.12) ────────────────┐
 data/postings_     │  pipeline/build.py                                                   │
 sample.csv.gz ───► │   1. clean text                                                      │
 patterns/*.jsonl ─►│   2. spaCy nlp.pipe: EntityRuler(SKILL, JOB_TITLE) → NER (ORG, GPE)  │
                    │      PhraseMatcher, lemmas, noun_chunks, dep-parse (required/pref.)  │
                    │   3. NLTK: tokenize, stopwords, FreqDist, ConditionalFreqDist,        │
                    │      Bigram/Trigram collocations (likelihood ratio)                  │
                    │   4. write site/data/*.json                                          │
                    └──────────────────────────────────┬───────────────────────────────────┘
                                                       ▼
            site/ (publish dir, served by Netlify CDN)
              index.html, app.js, charts (Chart.js / D3)
              data/top_skills.json, skill_phrases.json, companies.json,
                   locations.json, job_titles.json, skills_by_title.json,
                   postings_index.json (small per-posting summaries)
              patterns/skills.jsonl, job_titles.jsonl   ← same gazetteers spaCy used
              nltk_data.zip                             ← for Pyodide
                                                       ▼
            Browser
              Dashboard: renders the precomputed JSON (instant)
              "Analyze a posting" tab (optional): Pyodide + NLTK in a Web Worker
                 → tokens/stopwords/FreqDist/bigrams on pasted text
                 → skill/title matching with the shipped patterns (JS or Python
                   string matching — a lightweight stand-in for spaCy's matcher)
```

### Why this is the right call

| Requirement | How it's met |
|---|---|
| Uses NLTK **and** spaCy in one app | Both run in the same `pipeline/build.py`; NLTK also runs live in the browser |
| Deployed on Netlify | Netlify runs the build and hosts the output; no external server |
| Most in-demand skills | spaCy matcher finds skills → NLTK `FreqDist` (document frequency) |
| Common skill phrases | NLTK collocations, cross-checked with spaCy noun chunks |
| Companies, locations, job titles | spaCy NER (ORG/GPE) + EntityRuler (JOB_TITLE), evaluated against dataset columns |
| Fast, free, reliable | Static files on a CDN; zero runtime cost; nothing to cold-start |

Honest limitation to state in the report: live analysis of *pasted* text uses
NLTK plus gazetteer matching in the browser; full spaCy NER is applied only to
the dataset at build time, because no Netlify runtime or Pyodide can run spaCy.

### Alternative (fallback) — precompute in GitHub Actions

If the Netlify build is slow or flaky, run `pipeline/build.py` in a GitHub
Action, commit `site/data/*.json`, and make the Netlify build a plain static
publish (`command = ""`). Same architecture, NLP just runs on GitHub's runner.
Keep the Netlify-build route as the default: it shows Netlify running the
Python NLP, which matches the assignment wording best.

## 4. Starter config

`netlify.toml`:

```toml
[build]
  command = "python -m nltk.downloader -d ./nltk_data punkt_tab stopwords && python pipeline/build.py"
  publish = "site"

[build.environment]
  PYTHON_VERSION = "3.12"
  NLTK_DATA = "/opt/build/repo/nltk_data"

[[headers]]
  for = "/data/*"
  [headers.values]
    Cache-Control = "public, max-age=3600"
```

(Or vendor `nltk_data/` into the repo and drop the downloader step — this also
avoids NLTK 3.10's proxy refusal noted in [02-nltk.md](02-nltk.md).
`/opt/build/repo` is Netlify's checkout path; alternatively set
`nltk.data.path` inside `build.py` relative to `__file__`.)

`requirements.txt`:

```text
spacy==3.8.*
nltk==3.10.*
pandas
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```

Before pushing, pin the Python version to one spaCy 3.8 publishes wheels for
(3.12 is safe; we verified 3.13 locally). Test with the Netlify CLI:
`npx netlify-cli build` reproduces the build locally.

## Sources

- Available software at build time: https://docs.netlify.com/build/configure-builds/available-software-at-build-time/
- Manage build dependencies (Python / pip / Pipenv): https://docs.netlify.com/build/configure-builds/manage-dependencies/
- Functions overview & get started (TS/JS, Go): https://docs.netlify.com/build/functions/overview/ , https://docs.netlify.com/build/functions/get-started/
- Functions configuration (memory, 60 s, 15 min, 6 MB): https://docs.netlify.com/build/functions/configuration/
- Scheduled functions (30 s): https://docs.netlify.com/build/functions/scheduled-functions/
- Netlify Server (Node.js, Early Access): https://docs.netlify.com/ , https://docs.netlify.com/build/server/lifecycle/
- Support forum, Python functions not supported: https://answers.netlify.com/t/not-able-to-deploy-python-script-on-netlify-functions/89550
- Pyodide packages list: https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- Pyodide loading packages / micropip: https://pyodide.org/en/stable/usage/loading-packages.html
- spaCy in Pyodide request: https://github.com/pyodide/pyodide-recipes/issues/179
