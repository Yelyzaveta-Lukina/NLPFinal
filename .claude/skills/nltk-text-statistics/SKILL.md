---
name: nltk-text-statistics
description: "How this project uses NLTK: word_tokenize/punkt_tab, stopwords plus job-ad boilerplate, FreqDist document frequency, ConditionalFreqDist per title, bigram/trigram collocations with likelihood ratio, vendored nltk_data, and the nltk==3.9.4 pin that matches Pyodide. Use for any NLTK code or question."
user-invocable: false
metadata:
  roster-id: S2
  owner: nltk-expert
---

# NLTK text statistics (S2)

**Owner:** `nltk-expert` · **Used by:** `nltk-expert`, `pipeline-engineer`, `pyodide-engineer`, `eval-analyst`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Tokenize with `word_tokenize` (needs `punkt_tab`, not `punkt`). It keeps `C++`, `.NET`, `Node.js`, `CI/CD`; splits `C#`. Don't drop symbol tokens with `isalpha()` before skills are matched.
- Stopwords: `set(stopwords.words("english"))` (198 words) **plus** the project boilerplate list (experience, team, opportunity, EEO phrases...).
- "In-demand" = **document frequency**: one `set` of skills per posting into `FreqDist`; report % of postings.
- Per title: `ConditionalFreqDist((title_id, skill_id) ...)`.
- Collocations: `BigramCollocationFinder.from_documents(sentences)` (one lowercase alphabetic token list **per sentence**, stopwords still in) → `apply_freq_filter(5)` → `apply_word_filter(lambda w: w in STOP)` → `nbest(BigramAssocMeasures.likelihood_ratio, 50)`. Never remove stopwords before pairing (creates fake pairs like "learning project") and never concatenate postings into one stream (creates cross-posting pairs). PMI only after a frequency filter (it over-rewards rare pairs).
- Data: load from the vendored, English-only `nltk_data/` zips via `analyzer.init(path)`, which **replaces** `nltk.data.path` (an `insert(0, ...)` lets a stray unzipped `~/nltk_data` win over our zips); never `nltk.download()` in build or browser.
- Version: **`nltk==3.9.4` everywhere** — the build pins the version Pyodide ships, so build and browser give identical results. Don't upgrade one side alone (3.10 also refuses proxied downloads unless `NLTK_ALLOW_PROXIED_URLOPEN=1`).
- References: `knowledge/nltk-expert/`, `docs/02-nltk.md`.
