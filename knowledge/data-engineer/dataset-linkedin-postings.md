# LinkedIn Job Postings (2023–2024) — Kaggle, by arshkon

Source: https://www.kaggle.com/datasets/arshkon/linkedin-job-postings

- **License: CC BY-SA 4.0**
- 124,000+ postings from 2023–2024; `postings.csv` ≈ 517 MB (version ≈ 556 MB).
- Columns of the postings file: `job_id`, `company_id`, `title`, `description`,
  `max_salary`, `med_salary`, `min_salary`, `pay_period`,
  `formatted_work_type`, `location`, `applies`, `original_listed_time`,
  `remote_allowed`, `views`, `job_posting_url`, `application_url`,
  `application_type`, `expiry`, `closed_time`, `formatted_experience_level`,
  `skills_desc`, `listed_time`, `posting_domain`, `sponsored`, `work_type`,
  `currency`, `compensation_type`.
- Company details (name, description, HQ, size) are in a companies file joined
  on `company_id`. File names differ between dataset versions — **list the
  files after download** (`kaggle datasets files arshkon/linkedin-job-postings`)
  and check whether `company_name` is already in the postings file.

Alternative mirror without login: https://huggingface.co/datasets/xanderios/linkedin-job-postings
(33,246 rows, Parquet, 135 MB, same columns, license not stated → credit the
original CC BY-SA source).

## Deliverable

`data/postings_sample.csv.gz` — ~3,000 rows, seed 42, columns:
`job_id, title, company_name, location, description, skills_desc,
formatted_experience_level, formatted_work_type, remote_allowed, listed_time`
plus `data/README.md` (source, license, date, sampling code, row count).
