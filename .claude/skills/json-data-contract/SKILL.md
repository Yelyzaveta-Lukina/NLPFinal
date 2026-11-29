---
name: json-data-contract
description: "The versioned contract between the Python build and the browser: files in site/data/, their shapes, JSON Schemas in schemas/, compact UTF-8 encoding, size budget and change process. Use when producing or consuming site/data/*.json or the analyzer's result object."
user-invocable: false
metadata:
  roster-id: S7
  owner: pipeline-engineer
---

# Static JSON data contract (S7)

**Owner:** `pipeline-engineer` · **Used by:** `nltk-expert`, `spacy-expert`, `pipeline-engineer`, `pyodide-engineer`, `frontend-engineer`, `test-engineer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Files and shapes: see `knowledge/pipeline-engineer/data-contract.md` (meta, top_skills, skill_phrases, companies, locations, job_titles, skills_by_title, required_preferred, eval).
- Every file has a schema in `schemas/<name>.schema.json` (Draft 2020-12); the build validates all outputs and fails on any error.
- Encoding: `json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True, allow_nan=False)`.
- `meta.json.schema_version` is bumped on any breaking change; frontend checks it.
- Analyzer result (worker → page): `{tokens_top:[{w,n}], bigrams:[{a,b,score}], skills:[{id,start,end}], titles:[{id,start,end}]}` with character offsets.
- Size budget: `site/data/` < 1 MB total.
- Changes need orchestrator sign-off and updates to schemas, tests and frontend in the same PR.
