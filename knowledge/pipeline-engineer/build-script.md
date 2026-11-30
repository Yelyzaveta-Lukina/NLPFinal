# pipeline/build.py — structure

Runs as the Netlify build command (`python pipeline/build.py`, Bash, Ubuntu 24.04,
dependencies auto-installed from `requirements.txt`). Must finish in a few
minutes and fail loudly (non-zero exit) on any problem.

```text
1. load   data/postings_sample.csv.gz            (pandas)
2. clean  text_cleaning.clean(text)               (shared with data-engineer rules)
3. spaCy  nlp = build_nlp(patterns/)              (spacy-expert's module)
          for doc, meta in nlp.pipe(((t, m) ...), as_tuples=True, batch_size=64)
4. NLTK   counts, collocations                    (nltk-expert's module)
5. join   per-posting records -> aggregates
6. write  site/data/*.json (+ meta.json), copy patterns/*.jsonl, build site/nltk_data.zip
7. check  validate every file against schemas/ ; exit 1 on error
```

Rules:
- Pure functions in `pipeline/nlp_spacy.py` and `pipeline/nlp_nltk.py`; `build.py`
  only orchestrates (easy to unit-test with fixture postings).
- `nlp.pipe(..., as_tuples=True)` keeps `job_id` attached to each Doc
  (spaCy docs: input `(text, context)` → output `(doc, context)`).
- Call `analyzer.init(str(ROOT / "nltk_data"))`, which sets `nltk.data.path[:] = [that folder]` — never download in the build. (Use `nltk.data.path[:] = [...]`, not `insert(0, ...)`: NLTK's `find()` prefers an unzipped package in *any* path entry over our zips, so a stray `~/nltk_data` would silently win — found by the test suite; the code does this in `analyzer.init()`.)
- Log counts and timings, never raw posting text (deploy logs may be public).
- Deterministic: sorted outputs, fixed seed, no timestamps inside data files
  except `meta.json.generated_at`.
