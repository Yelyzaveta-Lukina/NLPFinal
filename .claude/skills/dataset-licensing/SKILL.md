---
name: dataset-licensing
description: "Rules for the job postings dataset: Kaggle download once locally, seeded ~3,000-row gzip sample, columns kept, CC BY-SA 4.0 attribution and share-alike, O*NET CC BY 4.0 credit, no personal data. Use for anything touching data/, attribution or licensing."
user-invocable: false
metadata:
  roster-id: S6
  owner: data-engineer
---

# Dataset handling and licensing (S6)

**Owner:** `data-engineer` · **Used by:** `data-engineer`, `eval-analyst`, `technical-writer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Source: "LinkedIn Job Postings (2023–2024)" by arshkon, Kaggle, **CC BY-SA 4.0**.
- Download once, locally: `kaggle datasets download arshkon/linkedin-job-postings -p data/raw --unzip` (token in `KAGGLE_API_TOKEN`). `data/raw/` is git-ignored. Never download in Netlify.
- Commit only `data/postings_sample.csv.gz` (~3,000 rows, `random_state=42`) and `data/README.md` (source, license, date, steps, row counts).
- Derived data (`site/data/*.json`) is CC BY-SA 4.0 too; footer carries TASL attribution and "sample of N postings".
- O*NET-derived patterns carry the O*NET CC BY 4.0 modification credit.
- No tokens, emails or phone numbers in git, logs or `site/`.
- References: `knowledge/data-engineer/`.
