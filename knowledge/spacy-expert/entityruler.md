# EntityRuler

Source: https://spacy.io/api/entityruler

## Config (`nlp.add_pipe("entity_ruler", config={...})`)

| Option | Default | Meaning |
|---|---|---|
| `phrase_matcher_attr` | `None` | attribute for the internal PhraseMatcher, e.g. `"LOWER"` for case-insensitive |
| `validate` | `False` | validate patterns (passed to Matcher/PhraseMatcher) |
| `overwrite_ents` | `False` | overwrite existing (model) entities when they overlap |
| `ent_id_sep` | `"\|\|"` | internal separator for entity IDs |
| `scorer` | `spacy.scorer.get_ner_prf` | scoring method |

## Pattern format

Dicts with `"label"`, `"pattern"`, optional `"id"`:

```python
{'label': 'ORG', 'pattern': 'Apple'}                                       # phrase pattern
{'label': 'GPE', 'pattern': [{'lower': 'san'}, {'lower': 'francisco'}]}    # token pattern
```

String patterns go through the PhraseMatcher (fast); list patterns go through
the Matcher (flexible).

## Methods and properties

- `ruler.add_patterns(patterns)`
- `ruler.remove(ent_id)` — `ValueError` if the id doesn't exist
- `ruler.to_disk("/path/to/patterns.jsonl")` / `ruler.from_disk(...)` — JSONL
- `ruler.labels`, `ruler.ent_ids`, `ruler.patterns`
- `ent.ent_id_` on matched spans gives the pattern's `id` (canonical skill id)

## Project config (verified locally)

```python
ruler = nlp.add_pipe("entity_ruler", before="ner",
                     config={"phrase_matcher_attr": "LOWER", "overwrite_ents": True})
ruler.add_patterns([
  {"label": "SKILL", "pattern": [{"LOWER": "c++"}], "id": "cpp"},
  {"label": "SKILL", "pattern": [{"LOWER": "c"}, {"ORTH": "#"}], "id": "csharp"},
  {"label": "SKILL", "pattern": [{"LOWER": "ci"}, {"ORTH": "/"}, {"LOWER": "cd"}], "id": "ci-cd"},
  {"label": "JOB_TITLE", "pattern": [{"LOWER": {"IN": ["senior","sr","lead"]}, "OP": "?"},
                                      {"LOWER": "data"},
                                      {"LOWER": {"IN": ["analyst","engineer","scientist"]}}]},
])
# "Sr Data Engineer needed: C++, C#, CI/CD." ->
# [('Sr Data Engineer','JOB_TITLE',''), ('C++','SKILL','cpp'), ('C#','SKILL','csharp'), ('CI/CD','SKILL','ci-cd')]
```

The shared pattern files are `patterns/skills.jsonl` and
`patterns/job_titles.jsonl`, owned by `taxonomy-curator`.
