---
name: nltk-text-statistics
description: "How this project uses NLTK: word_tokenize/punkt_tab, stopwords plus job-ad boilerplate, FreqDist document frequency, ConditionalFreqDist per title, bigram/trigram collocations with likelihood ratio, vendored nltk_data, and the NLTK 3.10 vs Pyodide 3.9.4 split. Use for any NLTK code or question."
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
- Collocations: `BigramCollocationFinder.from_words(tokens)` → `apply_freq_filter(5)` → word/ngram filters → `nbest(BigramAssocMeasures.likelihood_ratio, 50)`. PMI only after a frequency filter (it over-rewards rare pairs).
- Data: load from vendored `nltk_data/` via `nltk.data.path.insert(0, ...)`; never `nltk.download()` in build or browser. NLTK 3.10 refuses proxied downloads unless `NLTK_ALLOW_PROXIED_URLOPEN=1`.
- Browser: Pyodide ships **NLTK 3.9.4**; use only APIs present in both versions.
- References: `knowledge/nltk-expert/`, `docs/02-nltk.md`.
