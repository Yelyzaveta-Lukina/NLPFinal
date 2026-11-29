# Decision log

Owned by `orchestrator`. One row per decision.

| Date | Decision | Why | Owner |
|---|---|---|---|
| 2026-11-29 | Everything runs on Netlify: NLTK + spaCy at build time → static JSON; NLTK live in the browser via Pyodide | Netlify Functions can't run Python; Pyodide can't run spaCy | human lead |
| 2026-11-29 | Pin `nltk==3.9.4` in the build (was `3.10.*`) | Same version as Pyodide's built-in NLTK → identical build and browser results; verified on Python 3.12 | human lead |
| 2026-11-29 | Python 3.12 on Netlify; exact pins in root `requirements.txt` | spaCy 3.8.18 has cp312 `manylinux_2_28` wheels; full install verified in ~20 s | human lead |
| 2026-11-29 | Vendor English-only `nltk_data/` (stopwords, punkt_tab, VADER zips, ~195 KB) | No downloads at build or in the browser; NLTK reads zips directly; same files ship to Pyodide | human lead |
| 2026-11-29 | Collocations: per-sentence `from_documents`, stopwords filtered after pairing | Removes fake pairs across stopwords and across postings (verified) | human lead |
| 2026-11-29 | Don't add `netlify.toml` until `pipeline/build.py` exists | A build command pointing at a missing file fails every deploy | human lead |
| 2026-11-29 | Commit a **synthetic demo sample** (1,000 fictional postings, `scripts/make_demo_sample.py`, seed 42), labelled synthetic in `data/README.md`, `data/sample_info.json`, `meta.json` and a UI banner; ship `scripts/make_sample.py` to rebuild the real 3,000-row Kaggle sample | No Kaggle token in the build environment and no licensed public copy found; never present synthetic data as real | orchestrator (escalate: human lead to swap in real data) |
| 2026-11-29 | Data contract v1 adds `noun_phrases`, `sentiment`, `top_words`, `examples`, `eval` and extra fields (`skill_phrases.n/known_skill`, `required_preferred.unspecified_pct/n_mentions`, `companies/locations.pct`, `meta.data_kind`); `schema_version` stays 1 (first published version) | Requested features (VADER tone, spaCy noun chunks, displaCy examples) need files; nothing was published before | orchestrator + pipeline-engineer |
| 2026-11-29 | Browser and build share `analyzer/analyzer.py` + `pipeline/text_cleaning.py` (copied to `site/py/` by the build, git-ignored) | One tokenizer/stopword/boilerplate/collocation/VADER implementation; build and Pyodide give the same numbers | orchestrator |
| 2026-11-29 | `analyzer.init()` sets `nltk.data.path` to the vendored folder **only** | Found by tests: NLTK's `find()` prefers any unzipped `~/nltk_data` over our zips, so `insert(0, ...)` didn't guarantee vendored data | nltk-expert |
| 2026-11-29 | Boilerplate *sentences* (EEO, benefits) are skipped for NLTK counts, collocations, VADER and noun chunks | They dominated every ranking; filtering by sentence markers is shared by build and browser | nltk-expert + spacy-expert |
| 2026-11-29 | VADER tone = mean of per-sentence compound scores, labels at ±0.05 | VADER is tuned for short texts; whole-posting scores saturate | nltk-expert |
| 2026-11-29 | Vendor Chart.js 4.6.2 in `site/vendor/` (MIT) instead of a CDN | No third-party call for the dashboard; works when jsDelivr is blocked | frontend-engineer |
| 2026-11-29 | Pyodide loads from the pinned jsDelivr CDN; `?pyodide=/same-origin/path/` overrides it for testing only (same-origin absolute paths only) | Allows a real-browser test with a self-hosted official release; prevents loading foreign scripts | pyodide-engineer |
| 2026-11-29 | Add `netlify.toml` (build `python pipeline/build.py`, publish `site`, Python 3.12, security headers, 1 h cache on generated assets); no CSP yet | `build.py` works and passes `netlify build --offline`; a CSP for Pyodide is untested | netlify-engineer |
| 2026-11-29 | Test-only deps in `requirements-dev.txt` (pytest, playwright 1.63.0 matching the preinstalled Chromium, pytest-playwright); build pins unchanged | Netlify installs `requirements.txt` only | test-engineer |
| 2026-11-29 | Push to `main` at the human lead's explicit request | Lead asked to push everything to main | human lead |
| 2026-11-29 | `scripts/make_sample.py` rewritten as a standalone, standard-library-only script (Python 3.8+), with the input path as an argument and two passes over the CSV | Lets the human lead run it on a Mac with the built-in `python3` and attach the small outputs; the scrub rules are copied from `pipeline/text_cleaning.py` and a test keeps them identical | human lead |
