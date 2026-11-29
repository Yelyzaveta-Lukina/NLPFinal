# Skill and job-title patterns

Owned by `taxonomy-curator`. These files are the single vocabulary for the
whole app: spaCy's EntityRuler uses them at build time (`pipeline/nlp_spacy.py`),
and the browser analyzer (`analyzer/analyzer.py`, running in Pyodide) uses the
same files, copied to `site/patterns/` by the build.

| File | Contents |
|---|---|
| `skills.jsonl` | 152 canonical skills, 296 patterns (`label: "SKILL"`) |
| `job_titles.jsonl` | 41 canonical job titles, 111 patterns (`label: "JOB_TITLE"`) |
| `skill_meta.json` | `{"skills": {id: {name, category}}, "job_titles": {id: {name, family}}}` |

## Format

EntityRuler JSONL (https://spacy.io/api/entityruler): one object per line with
`label`, `pattern` and `id`.

```json
{"label": "SKILL", "pattern": "machine learning", "id": "machine-learning"}
{"label": "SKILL", "pattern": "ml", "id": "machine-learning"}
{"label": "SKILL", "pattern": [{"LOWER": "c"}, {"ORTH": "#"}], "id": "csharp"}
```

Rules (project rules, see `.claude/skills/skill-patterns/SKILL.md`):

- Phrase patterns are lowercase; the ruler matches on `LOWER`.
- Every pattern has a kebab-case `id`; aliases share the id (`ml`, `machine learning`).
- Token patterns are used only where spaCy splits a term or case matters
  (`C#` → `C` `#`, `CI/CD` → `CI` `/` `CD`, `R`, `Rust`, `Excel`). Every
  token-pattern skill also has phrase aliases, because the browser matcher
  uses phrase patterns only.
- A phrase never appears twice, and no phrase is both a skill and a job title.

## Ambiguous words left out or guarded

| Word | Decision |
|---|---|
| `go` | only `golang`, `go programming` |
| `r` | case-sensitive token pattern `R` (build only) plus `r programming`, `r language`, `rstudio` |
| `swift` | left out (common English word) |
| `spring` | only `spring boot`, `spring framework` |
| `excel` | case-sensitive token pattern `Excel` (build only) plus `microsoft excel`, `ms excel`, `advanced excel`, `excel spreadsheets` |
| `rust` | case-sensitive token pattern `Rust` (build only) plus `rust programming`, `rust language` |
| `rails`, `epic`, `documentation`, `flexibility`, `experimentation` | left out (too often used in a non-skill sense) |

Known trade-off: case-sensitive token patterns (`R`, `Rust`, `Excel`) can still
match a sentence-initial verb ("Excel in a fast-paced…"). The eval-analyst
tracks these as false positives.

## Sources

Hand-curated by the project team in Nov 2026 from general knowledge of job-ad
vocabulary (programming languages, data and cloud tools, business and soft
skills). No O*NET or ESCO files were downloaded or copied, so no third-party
license applies to these lists; if O*NET 31.0 data is added later, add its
CC BY 4.0 credit text (see `knowledge/taxonomy-curator/onet.md`) here and in
the site footer.

## Checks

`pytest tests/test_patterns.py` validates the JSONL, unique phrases, lowercase
phrases, ids present in `skill_meta.json`, and a phrase alias for every
token-pattern skill.
