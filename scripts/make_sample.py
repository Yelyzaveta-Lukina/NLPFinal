"""Build the REAL sample from the Kaggle LinkedIn Job Postings dataset.

Owned by data-engineer. Run once, locally (never on Netlify):

    pip install kaggle
    export KAGGLE_API_TOKEN=...            # Kaggle > Settings > API; never commit it
    kaggle datasets download arshkon/linkedin-job-postings -p data/raw --unzip
    python scripts/make_sample.py          # writes data/postings_sample.csv.gz (+ sample_info.json)

Steps (``knowledge/data-engineer/cleaning-and-privacy.md``): keep needed
columns -> drop rows without title/description -> keep 300-15,000 chars ->
dedupe on (title, description) -> sample n=3000 with random_state=42 ->
scrub emails/phones/URLs from the description -> normalize locations.
Row counts after each step are printed; copy them into ``data/README.md``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
from text_cleaning import normalize_location, scrub_personal_data  # noqa: E402

KEEP = ["job_id", "company_id", "company_name", "title", "location", "description", "skills_desc",
        "formatted_experience_level", "formatted_work_type", "remote_allowed", "listed_time"]
OUT_COLS = ["job_id", "title", "company_name", "location", "description", "skills_desc",
            "formatted_experience_level", "formatted_work_type", "remote_allowed", "listed_time"]


def load(raw: Path) -> pd.DataFrame:
    """Read postings.csv; join company names from companies/companies.csv if needed."""
    df = pd.read_csv(raw / "postings.csv", usecols=lambda c: c in KEEP)
    if "company_name" not in df.columns:
        comp = pd.read_csv(raw / "companies" / "companies.csv", usecols=["company_id", "name"])
        df = df.merge(comp.rename(columns={"name": "company_name"}), on="company_id", how="left")
    return df


def build(df: pd.DataFrame, n: int, seed: int) -> tuple[pd.DataFrame, list[tuple[str, int]]]:
    counts = [("raw rows", len(df))]
    df = df.dropna(subset=["title", "description"])
    counts.append(("with title and description", len(df)))
    df = df[df["description"].str.len().between(300, 15000)]
    counts.append(("description 300-15,000 chars", len(df)))
    df = df.drop_duplicates(subset=["title", "description"])
    counts.append(("after dedupe on (title, description)", len(df)))
    df = df.sample(n=min(n, len(df)), random_state=seed).copy()
    counts.append((f"sample (random_state={seed})", len(df)))
    df["description"] = df["description"].map(scrub_personal_data)
    if "skills_desc" in df.columns:
        df["skills_desc"] = df["skills_desc"].map(lambda v: scrub_personal_data(v) if isinstance(v, str) else v)
    df["location"] = df["location"].map(normalize_location)
    for col in OUT_COLS:
        if col not in df.columns:
            df[col] = None
    return df[OUT_COLS], counts


def main() -> None:
    ap = argparse.ArgumentParser(description="Build data/postings_sample.csv.gz from the Kaggle download")
    ap.add_argument("--raw", type=Path, default=ROOT / "data" / "raw")
    ap.add_argument("--n", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    sample, counts = build(load(args.raw), args.n, args.seed)
    out = ROOT / "data" / "postings_sample.csv.gz"
    sample.to_csv(out, index=False, compression={"method": "gzip", "mtime": 0})
    for step, k in counts:
        print(f"{step:45s} {k:>8,}")
    info = {
        "kind": "kaggle-sample",
        "label": "Sample of LinkedIn Job Postings (2023-2024) by arshkon, Kaggle, CC BY-SA 4.0",
        "generator": "scripts/make_sample.py",
        "seed": args.seed,
        "n_rows": len(sample),
        "row_counts": [{"step": s, "rows": k} for s, k in counts],
        "note": "Real postings, sampled and cleaned (URLs, emails and phone numbers removed).",
    }
    (ROOT / "data" / "sample_info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
