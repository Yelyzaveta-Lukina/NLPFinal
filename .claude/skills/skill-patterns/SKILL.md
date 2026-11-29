---
name: skill-patterns
description: "The shared skill/job-title vocabulary: EntityRuler JSONL format, canonical ids and aliases, O*NET/ESCO seeding, promoting NLTK collocations to patterns, and how the same files serve spaCy at build time and the browser analyzer. Use when adding, matching or evaluating skills or titles."
user-invocable: false
metadata:
  roster-id: S5
  owner: taxonomy-curator
---

# Skill and job-title patterns (S5)

**Owner:** `taxonomy-curator` · **Used by:** `nltk-expert`, `spacy-expert`, `taxonomy-curator`, `pyodide-engineer`, `eval-analyst`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Files: `patterns/skills.jsonl`, `patterns/job_titles.jsonl`, `patterns/skill_meta.json` (id → display name, category), `patterns/README.md` (sources + O*NET credit).
- Line format: `{"label": "SKILL", "pattern": "machine learning", "id": "machine-learning"}`; token patterns are lists of dicts.
- Phrase patterns are lowercase; every pattern has a kebab-case `id`; aliases share the id.
- Every token-pattern skill also gets a phrase alias, because the browser matcher uses phrase patterns only.
- Avoid ambiguous English words (go, r, swift, spring, excel) unless context-guarded.
- Promotion loop: NLTK collocations → curator confirms → pattern added → eval-analyst checks precision.
- Seeds: O*NET 31.0 Software Skills (Hot Technology = Y), Sample of Reported Titles; ESCO for soft skills.
- References: `knowledge/taxonomy-curator/`.
