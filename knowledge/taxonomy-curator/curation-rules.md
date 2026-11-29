# Curation rules (project)

1. Seed: O*NET Hot Technologies + a hand list of ~50 soft skills (ESCO).
2. Target size: 200–400 canonical skills; quality over coverage.
3. Add aliases: abbreviations (ML, NLP, JS, k8s), spellings (Postgres /
   PostgreSQL), plurals only if the matcher uses LOWER (it does).
4. Ambiguity: avoid patterns that are common English words ("go", "r",
   "excel" as verb, "swift", "spring"). Use token patterns with context or
   leave them out and note it in `patterns/README.md`.
5. Promotion loop: `nltk-expert` sends ranked collocations → keep those that
   are skills → add with an `id` → `eval-analyst` checks precision on the
   labelled set.
6. Every change: update `skill_meta.json`, run `pytest tests/test_patterns.py`
   (valid JSONL, unique ids, lowercase phrases, no duplicates).
