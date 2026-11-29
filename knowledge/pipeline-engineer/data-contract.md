# Data contract v1 (`site/data/`)

Owned by pipeline-engineer; changes need orchestrator sign-off and a bump of
`schema_version`. All files: UTF-8, compact JSON, CC BY-SA 4.0.

| File | Shape |
|---|---|
| `meta.json` | `{schema_version:1, generated_at, n_postings, source, license, spacy_model, nltk_version}` |
| `top_skills.json` | `[{id, name, category, n_postings, pct}]` sorted by pct desc |
| `skill_phrases.json` | `[{phrase, measure:"likelihood_ratio", score, freq}]` |
| `companies.json` | `[{name, n_postings, source:"ner"|"column"}]` |
| `locations.json` | `[{name, n_postings}]` |
| `job_titles.json` | `[{id, name, n_postings}]` |
| `skills_by_title.json` | `{title_id: [{id, pct}]}` |
| `required_preferred.json` | `[{id, required_pct, preferred_pct}]` |
| `eval.json` | metrics from eval-analyst (P/R/F per label) |

Size budget: whole `data/` folder < 1 MB.
