# Data

Owned by `data-engineer`.

> **The committed sample is REAL.** `postings_sample.csv.gz` holds 3,000
> postings sampled from the Kaggle dataset "LinkedIn Job Postings (2023–2024)"
> by arshkon (https://www.kaggle.com/datasets/arshkon/linkedin-job-postings),
> CC BY-SA 4.0. The project lead made it on their own computer on 2026-11-29 with
> `scripts/make_sample.py` (v2), then attached the two output files. The
> `postings.csv` itself was never added to this repository.

## How this sample was made

| Step | Rows |
|---|---|
| rows in `postings.csv` (516,843,769 bytes, SHA-256 `de33f27c…a6ea`) | 123,849 |
| title + description of 300–15,000 characters | 122,726 |
| after dedupe on (title, description) | 109,794 |
| random sample, `random.Random(42)` | 3,000 |

- Company names came from the `company_name` column of `postings.csv`.
- 825 fields had URLs, emails or phone numbers removed by the script. One
  more field was re-scrubbed in this repo with `make_sample.py` v3: v2 missed a
  URL that only appeared after a phone number glued to it ("…1234www.site.com")
  was removed. The scrubber now repeats until nothing changes, and the result is
  identical to running v3 on the same file. `sample_info.json` records this
  under `post_processing`.
- Size: 3.8 MB gzipped. Descriptions are 300–14,168 characters (median 3,440).
- Checked when committed: 3,000 unique `job_id`s, the expected 10 columns, no
  emails, phone numbers or URLs (`tests/test_build.py` keeps checking this).

The old synthetic sample (1,000 fictional postings from
`scripts/make_demo_sample.py`) is no longer used. The generator stays in the
repo for demos.

## Files

| File | What it is | Committed |
|---|---|---|
| `postings_sample.csv.gz` | the sample the build reads (gzip CSV) | yes |
| `sample_info.json` | `kind` (`synthetic-demo` or `kaggle-sample`), seed, row counts; copied into `site/data/meta.json` | yes |
| `raw/` | the full Kaggle download | **never** (git-ignored; license and size) |

Columns (same for both kinds): `job_id`, `title`, `company_name`, `location`,
`description`, `skills_desc`, `formatted_experience_level`,
`formatted_work_type`, `remote_allowed`, `listed_time`.

## Demo sample (old, no longer used)

```bash
python scripts/make_demo_sample.py --n 1000 --seed 42
```

- 1,000 rows, about 147 KB gzipped. Descriptions are 1,029 to 1,789 characters
  long (median 1,388).
- 23 role families with weighted skill pools (data, software, cloud, business,
  finance, marketing, sales, healthcare, HR), five seniority levels, 32
  fictional companies (for example "Northwind Analytics", "Contoso Health"),
  20 US cities, and about 20% remote postings.
- About 40% of descriptions use HTML lists. About 15% contain a fictional
  `@….example.com` email and a `555-010-xxxx` phone number, so the cleaning
  step (`pipeline/text_cleaning.py`) gets exercised. These are removed before
  anything reaches `site/`.
- Output is byte-for-byte reproducible (fixed seed, gzip `mtime=0`).

## Rebuild the real sample

Source: "LinkedIn Job Postings (2023–2024)" by arshkon, Kaggle,
https://www.kaggle.com/datasets/arshkon/linkedin-job-postings, licensed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

1. Download `postings.csv` from the Kaggle dataset page in a browser (log in,
   then **Download**), or with the Kaggle CLI:

   ```bash
   pip install kaggle
   export KAGGLE_API_TOKEN=...   # or ~/.kaggle/access_token; never commit it
   kaggle datasets download arshkon/linkedin-job-postings -p data/raw --unzip
   ```

2. Build the sample. `scripts/make_sample.py` is a **single standalone file**
   that uses only the Python standard library (Python 3.8+; macOS's built-in
   `python3` works). No pandas, no spaCy, no other repo files:

   ```bash
   python3 scripts/make_sample.py ~/Downloads/postings.csv            # writes next to the input
   python3 scripts/make_sample.py data/raw/postings.csv --out-dir data  # or straight into data/
   ```

   Options: `--n 3000`, `--seed 42`, `--out-dir DIR`, and `--companies PATH`
   (only needed if `postings.csv` has no `company_name` column; by default it
   looks for `companies/companies.csv` next to the input).

   It reads the file twice so memory stays small. It keeps titled postings with
   300–15,000-character descriptions, removes duplicates on
   `(title, description)`, and picks 3,000 with `random.Random(42)`. In the
   picked rows it removes URLs, emails and phone numbers (the same rules as
   `pipeline/text_cleaning.py`, checked by `tests/test_make_sample.py`) and
   normalizes locations ("New York, New York" becomes "New York, NY"). It writes
   only the 10 columns the build needs, and `sample_info.json` with
   `kind: "kaggle-sample"`, the row count after each step, and the input's
   SHA-256.
3. Move both files into `data/`, run `python pipeline/build.py`, check the
   dashboard, and commit only `data/postings_sample.csv.gz`,
   `data/sample_info.json` and this README (with the row counts copied in).

Verified locally (not yet on the real Kaggle file):
- `tests/test_make_sample.py` checks it uses only the standard library, runs
  alone from an empty folder, filters, dedupes, scrubs, joins company names
  from `companies.csv`, gives byte-identical output for the same seed, and
  that `build.py` accepts the result.
- On a 493 MB, 124,000-row stand-in file (multi-line quoted descriptions) it
  took about 12 s and used under 40 MB of memory on Python 3.8 and 3.9, with
  identical output: a 4.5 MB gzip.
- The build then processed those 3,000 long postings in about 4 minutes, close
  to the 5-minute budget. Re-measure on the real sample.

## License and attribution

- The real sample and everything derived from it (`site/data/*.json`) are
  distributed under **CC BY-SA 4.0**. Attribution: *"LinkedIn Job Postings
  (2023–2024)" by arshkon, Kaggle, CC BY-SA 4.0. Sampled (3,000 postings),
  cleaned (URLs, emails and phone numbers removed) and analyzed.*
- The synthetic demo sample is original work of this project and is
  released under the same CC BY-SA 4.0 license for simplicity.

## Privacy

Descriptions are scrubbed of URLs, emails and phone numbers (in
`make_sample.py` and again in `build.py` through `text_cleaning.clean`). The
build logs counts and timings only, never posting text.
