# 03 — Free, public job postings dataset

> **Recommendation:** use **"LinkedIn Job Postings (2023–2024)"** on Kaggle
> (by *arshkon*, **CC BY-SA 4.0**). Download it once, build a cleaned
> **sample of ~2,000–5,000 postings**, and commit that sample (a few MB) to the
> repo with attribution. Do not commit or download the full 500+ MB file in the
> Netlify build.

Researched Nov 2026. Facts below come from the dataset pages; items marked
*verify* could not be confirmed from the public page and must be checked by the
data agent after downloading.

---

## 1. Primary: LinkedIn Job Postings (2023–2024) — Kaggle

- URL: https://www.kaggle.com/datasets/arshkon/linkedin-job-postings
- License: **CC BY-SA 4.0** (attribution + share-alike → our derived sample must
  also be CC BY-SA and credit the source; fine for a class project).
- Size: **124,000+ postings** from 2023–2024; `postings.csv` ≈ **517 MB**
  (~556 MB for the whole dataset version).
- Why it fits *every* feature of the app:

| App feature | Column(s) |
|---|---|
| Text for NLTK + spaCy | `description` (full posting text), `skills_desc` |
| Job titles (EntityRuler patterns + ground truth) | `title` |
| Locations (ground truth for spaCy GPE) | `location` |
| Companies (ground truth for spaCy ORG) | `company_id` → company file (*verify:* newer versions also have `company_name` directly in `postings.csv`) |
| Filters / extra charts | `formatted_experience_level`, `formatted_work_type`, `remote_allowed`, `min/med/max_salary`, `pay_period`, `listed_time` |

- Companion files (names differ between dataset versions — *verify*): company
  details (`companies.csv`: name, description, HQ city/state, size), employee
  counts, benefits, and in recent versions job→skill and industry mapping
  tables. A job→skill mapping, if present, is a free **evaluation label** for
  our skill extractor (it is coarse — categories like "IT", "Sales" — so
  use it for sanity checks, not exact-match scoring).

### Getting the file (Kaggle requires a free account)

Kaggle downloads need login, so a human or agent with a Kaggle API token does
this **once, locally**, never in the Netlify build:

```bash
pip install kaggle            # token: ~/.kaggle/kaggle.json (Kaggle > Settings > API)
kaggle datasets download -d arshkon/linkedin-job-postings -p data/raw --unzip
```

### Building the committed sample

```python
import pandas as pd
df = pd.read_csv("data/raw/postings.csv",
                 usecols=lambda c: c in {"job_id","company_name","company_id","title",
                     "description","skills_desc","location",
                     "formatted_experience_level","formatted_work_type",
                     "remote_allowed","listed_time"})
df = df.dropna(subset=["description", "title"])
df = df[df["description"].str.len().between(300, 15000)]
df = df.drop_duplicates(subset=["title", "description"])
sample = df.sample(n=3000, random_state=42)      # fixed seed = reproducible charts
sample.to_csv("data/postings_sample.csv.gz", index=False, compression="gzip")
```

Optional focus: filter to tech/data roles (`title` contains *data, engineer,
developer, analyst, scientist*) so the skill vocabulary is tighter — or keep a
mixed sample and let the UI filter by title. Add `data/README.md` with the
source URL, license (CC BY-SA 4.0), sampling code and date.

## 2. Alternatives (if Kaggle access is a problem)

| Dataset | Size / format | License | Pros / cons |
|---|---|---|---|
| **`xanderios/linkedin-job-postings`** (Hugging Face) — https://huggingface.co/datasets/xanderios/linkedin-job-postings | 33,246 rows, Parquet, 135 MB | **not stated** on page | Same columns as the Kaggle set (`title`, `description`, `location`, `company_id`, `skills_desc`, …) — appears to be a mirror of an earlier version. **No login needed** (`pd.read_parquet("hf://datasets/...")`). Unclear license → cite the original CC BY-SA source. |
| **1.3M LinkedIn Jobs & Skills (2024)** (Kaggle, *asaniczka*) — https://www.kaggle.com/datasets/asaniczka/1-3m-linkedin-jobs-and-skills-2024 | 1.3M rows; `job_skills.csv` alone ~673 MB | **ODC-By** | Has `job_skills` per posting (LLM-extracted skill lists) → great **evaluation ground truth**; separate `job_summary.csv` holds the text. Very large. |
| **`lukebarousse/data_jobs`** (Hugging Face) | 785,741 rows, Parquet, 231 MB | not stated | Has `job_title`, `company_name`, `job_location`, `job_skills` — but **no full description text**, so it can't feed NLTK/spaCy. Useful only as a skills/title vocabulary. |

## 3. Skill and job-title vocabularies (for PhraseMatcher / EntityRuler)

The matcher needs a seed list. Good free sources:

| Source | What | License |
|---|---|---|
| **O\*NET 31.0 Database** — https://www.onetcenter.org/database.html | "Technology Skills" (software/tools by occupation), Skills, and occupation titles + alternate titles (great JOB_TITLE patterns) | **CC BY 4.0** (U.S. Dept. of Labor) |
| **ESCO** (European Skills/Competences/Occupations) — https://esco.ec.europa.eu/en/use-esco/download | ~13k skills + ~3k occupations with synonyms | free download, attribution to the EU (check terms page) |
| NLTK collocations + spaCy noun chunks on our own sample | data-driven candidates (see 01 & 02) | ours |

Practical plan: start with a **hand-curated list of ~200–400 skills** (O*NET
Technology Skills + common soft skills like *communication, leadership,
project management*), add aliases (`ML`→machine learning, `JS`→JavaScript,
`k8s`→Kubernetes), and grow it with the NLTK collocation candidates.
Keep it in `patterns/skills.jsonl` and `patterns/job_titles.jsonl` (EntityRuler
format), so the *same* files are used by spaCy at build time and by the
browser live analyzer.

## 4. Data hygiene notes for the team

- Descriptions contain HTML remnants, bullets (`•`), URLs, emails, and long EEO
  legal paragraphs → strip HTML/URLs, normalise whitespace, and add EEO phrases
  to the NLTK boilerplate filter.
- Many postings duplicate across locations (same text, different city) →
  dedupe on `(title, description)` or you'll overcount skills.
- Don't publish personal data: drop recruiter emails/phone numbers from
  description text before writing any JSON shipped to the site.
- Attribution line for the site footer: *"Data: LinkedIn Job Postings
  (2023–2024) by arshkon on Kaggle, CC BY-SA 4.0. Sample of N postings."*
