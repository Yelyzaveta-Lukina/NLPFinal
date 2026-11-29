# Pattern files we publish (EntityRuler JSONL)

Source format: https://spacy.io/api/entityruler — one JSON object per line
with `label`, `pattern`, optional `id`; string pattern = phrase match,
list pattern = token match. Loaded with `ruler.from_disk(path)`.

## `patterns/skills.jsonl`

```json
{"label": "SKILL", "pattern": "machine learning", "id": "machine-learning"}
{"label": "SKILL", "pattern": "ml", "id": "machine-learning"}
{"label": "SKILL", "pattern": [{"LOWER": "c++"}], "id": "cpp"}
{"label": "SKILL", "pattern": [{"LOWER": "c"}, {"ORTH": "#"}], "id": "csharp"}
{"label": "SKILL", "pattern": [{"LOWER": "ci"}, {"ORTH": "/"}, {"LOWER": "cd"}], "id": "ci-cd"}
```

## `patterns/job_titles.jsonl`

```json
{"label": "JOB_TITLE", "pattern": "data analyst", "id": "data-analyst"}
{"label": "JOB_TITLE", "pattern": "software engineer", "id": "software-engineer"}
```

Rules:
- Phrase patterns are **lowercase** (ruler uses `phrase_matcher_attr: "LOWER"`).
- Every pattern has an `id` = canonical kebab-case skill; aliases share the id.
- Token patterns are needed when spaCy splits the term (verified: `C#` →
  `C`,`#`; `CI/CD` → `CI`,`/`,`CD`; `C++`, `.NET`, `Node.js` stay one token).
- `patterns/skill_meta.json` maps id → display name and category
  (`{"machine-learning": {"name": "Machine learning", "category": "data"}}`).
- The browser analyzer reads the same files; only phrase patterns are used
  there, so every token-pattern skill also needs a phrase alias (e.g. `"c#"`).
