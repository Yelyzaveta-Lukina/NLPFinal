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

## `patterns/title_only.jsonl` (added with the real data, Nov 2026)

Project rule. Two kinds of JOB_TITLE patterns that are matched **only against
a posting's title field** (`nlp_spacy.build_title_nlp`), never in description
text and never in the browser:

1. Words that are clearly titles in a title field but ambiguous in running text:
   `driver` ("device driver"), `server` ("web server"), `cook`, `controller`,
   `buyer`, `teller`, `physician` ("consult your physician"), `front desk`, ...
2. Role families as a fallback: `manager` → `other-manager`, `engineer` →
   `other-engineer`, ... `title_id()` always prefers a specific title over a family.

On the real sample, 48% of postings get a specific title, 42% a family and
10% nothing. `tests/test_patterns.py` checks that no title-only phrase appears
in `job_titles.jsonl` or `skills.jsonl`.

Real-data lessons: phrases must not be added just because the eval missed
them (that tunes the taxonomy to its own test set). Add a skill when it is
frequent in the sample (document frequency ≥ ~20 of 3,000 postings) and
unambiguous; leave bare `excel`, `word`, `outlook`, `windows`, `epic`,
`oracle`, `lean`, `pos`, `plc`, `networking` out.
