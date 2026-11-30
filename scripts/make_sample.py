#!/usr/bin/env python3
"""Make the real postings sample from the Kaggle "LinkedIn Job Postings (2023-2024)" file.

Standalone: only the Python 3 standard library (Python 3.8+), no pandas, no
spaCy, no other files from this repo. It runs on a Mac with the built-in
``python3``.

Usage:
    python3 make_sample.py ~/Downloads/postings.csv
    python3 make_sample.py ~/Downloads/postings.csv --out-dir ~/Downloads --n 3000 --seed 42

Writes two files into --out-dir (default: the folder that holds postings.csv):
    postings_sample.csv.gz   3,000 postings, only the columns the build needs
    sample_info.json         where the sample came from, counts after each step

Steps (``knowledge/data-engineer/cleaning-and-privacy.md``):
  1. keep rows with a title and a description of 300-15,000 characters
  2. drop duplicates on (title, description)
  3. pick n rows at random with random.Random(seed) -> same file every run
  4. remove URLs, email addresses and phone numbers from description and
     skills_desc; normalize the location ("New York, New York" -> "New York, NY")

The file is read twice (pass 1 finds eligible rows, pass 2 keeps the sampled
ones), so memory stays small even though postings.csv is ~500 MB.

Data: "LinkedIn Job Postings (2023-2024)" by arshkon, Kaggle,
https://www.kaggle.com/datasets/arshkon/linkedin-job-postings, CC BY-SA 4.0.
The sample is a modified (sampled + cleaned) version under the same license.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import random
import re
import sys
import time
import unicodedata
from pathlib import Path

SCRIPT_VERSION = 3
MIN_CHARS, MAX_CHARS = 300, 15000

# Columns written to the sample (the build reads these; missing ones are left empty).
OUT_COLS = ["job_id", "title", "company_name", "location", "description", "skills_desc",
            "formatted_experience_level", "formatted_work_type", "remote_allowed", "listed_time"]

# --- Privacy and location rules: keep identical to pipeline/text_cleaning.py ----
# (tests/test_make_sample.py checks that these stay the same as the build's.)
_URL = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>()]+")
_EMAIL = re.compile(r"(?i)\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b")
_PHONE = re.compile(r"(?<![\w$])(?:\+?1[\s.-]?)?(?:\(\d{3}\)\s?|\d{3}[\s.-])\d{3}[\s.-]\d{4}(?!\d)")
_SPACES = re.compile(r"[ \t\f\v ]+")

_STATES = {
    "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA",
    "colorado": "CO", "connecticut": "CT", "delaware": "DE", "florida": "FL", "georgia": "GA",
    "hawaii": "HI", "idaho": "ID", "illinois": "IL", "indiana": "IN", "iowa": "IA",
    "kansas": "KS", "kentucky": "KY", "louisiana": "LA", "maine": "ME", "maryland": "MD",
    "massachusetts": "MA", "michigan": "MI", "minnesota": "MN", "mississippi": "MS",
    "missouri": "MO", "montana": "MT", "nebraska": "NE", "nevada": "NV", "new hampshire": "NH",
    "new jersey": "NJ", "new mexico": "NM", "new york": "NY", "north carolina": "NC",
    "north dakota": "ND", "ohio": "OH", "oklahoma": "OK", "oregon": "OR", "pennsylvania": "PA",
    "rhode island": "RI", "south carolina": "SC", "south dakota": "SD", "tennessee": "TN",
    "texas": "TX", "utah": "UT", "vermont": "VT", "virginia": "VA", "washington": "WA",
    "west virginia": "WV", "wisconsin": "WI", "wyoming": "WY", "district of columbia": "DC",
}


def scrub_personal_data(text: str) -> str:
    """Remove URLs, email addresses and phone numbers.

    Repeats until nothing changes: removing one item can expose another
    (e.g. "call 310-555-1234www.site.com" -> "call www.site.com").
    """
    for _ in range(5):
        before = text
        text = _PHONE.sub("", _EMAIL.sub("", _URL.sub("", text)))
        if text == before:
            break
    return text


def normalize_location(value: object) -> str:
    """"New York, New York" -> "New York, NY"; any "remote" -> "Remote"; empty -> "Unknown"."""
    if not isinstance(value, str) or not value.strip():
        return "Unknown"
    text = _SPACES.sub(" ", unicodedata.normalize("NFKC", value)).strip()
    if "remote" in text.lower():
        return "Remote"
    parts = [p.strip() for p in text.split(",") if p.strip()]
    if len(parts) >= 2:
        state = _STATES.get(parts[1].lower(), parts[1])
        return f"{parts[0]}, {state}"
    return text
# ---------------------------------------------------------------------------------


def _raise_csv_limit() -> None:
    """Descriptions can be longer than csv's default 128 KB field limit."""
    limit = sys.maxsize
    while True:
        try:
            csv.field_size_limit(limit)
            return
        except OverflowError:
            limit //= 10


def _rows(path: Path):
    """Yield dict rows. newline='' is required for quoted multi-line descriptions."""
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise SystemExit(f"{path} looks empty")
        missing = {"title", "description"} - set(reader.fieldnames)
        if missing:
            raise SystemExit(f"{path} is missing column(s) {sorted(missing)}. Is this the Kaggle postings.csv?")
        for row in reader:
            yield row


def _eligible(row: dict) -> bool:
    title = (row.get("title") or "").strip()
    desc = row.get("description") or ""
    return bool(title) and MIN_CHARS <= len(desc) <= MAX_CHARS


def _key(row: dict) -> bytes:
    return hashlib.sha1(((row.get("title") or "") + "\x00" + (row.get("description") or "")).encode("utf-8")).digest()


def _load_companies(path: Path | None) -> dict:
    """company_id -> name, from companies.csv (only used if postings.csv has no company_name)."""
    if path is None or not path.exists():
        return {}
    names = {}
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            cid, name = (row.get("company_id") or "").strip(), (row.get("name") or "").strip()
            if cid and name:
                names[cid] = name
    return names


def _norm_id(value: str) -> str:
    """Kaggle exports ids as '1234.0' sometimes; compare them as integers."""
    value = (value or "").strip()
    return value[:-2] if value.endswith(".0") else value


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def make_sample(src: Path, out_dir: Path, n: int, seed: int, companies: Path | None) -> dict:
    t0 = time.time()
    _raise_csv_limit()

    # Pass 1: count, filter, dedupe -> list of eligible row numbers.
    total, with_text, eligible, seen = 0, 0, [], set()
    has_company_name = False
    for i, row in enumerate(_rows(src)):
        if i == 0:
            has_company_name = "company_name" in row
        total += 1
        if not _eligible(row):
            continue
        with_text += 1
        k = _key(row)
        if k in seen:
            continue
        seen.add(k)
        eligible.append(i)
        if total % 20000 == 0:
            print(f"  pass 1: read {total:,} rows...", flush=True)
    del seen
    if not eligible:
        raise SystemExit("no rows left after filtering - check the input file")

    chosen = sorted(random.Random(seed).sample(eligible, min(n, len(eligible))))
    wanted = set(chosen)

    company_names = {} if has_company_name else _load_companies(companies)

    # Pass 2: keep only the chosen rows, clean them, write the gzip CSV.
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / "postings_sample.csv.gz"
    kept, scrubbed_rows = 0, 0
    with open(out_csv, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as gz, \
            io.TextIOWrapper(gz, encoding="utf-8", newline="") as text:
        writer = csv.DictWriter(text, fieldnames=OUT_COLS, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for i, row in enumerate(_rows(src)):
            if i not in wanted:
                continue
            out = {c: (row.get(c) or "") for c in OUT_COLS}
            if not has_company_name:
                out["company_name"] = company_names.get(_norm_id(row.get("company_id", "")), "")
            for col in ("description", "skills_desc"):
                before = out[col]
                out[col] = scrub_personal_data(before)
                if out[col] != before:
                    scrubbed_rows += 1
            out["location"] = normalize_location(out["location"])
            writer.writerow(out)
            kept += 1

    info = {
        "kind": "kaggle-sample",
        "label": "Sample of LinkedIn Job Postings (2023-2024) by arshkon, Kaggle, CC BY-SA 4.0",
        "source": "https://www.kaggle.com/datasets/arshkon/linkedin-job-postings",
        "license": "CC BY-SA 4.0 (sampled and cleaned; same license)",
        "generator": "scripts/make_sample.py",
        "script_version": SCRIPT_VERSION,
        "python": sys.version.split()[0],
        "seed": seed,
        "n_rows": kept,
        "row_counts": [
            {"step": "rows in postings.csv", "rows": total},
            {"step": f"title + description {MIN_CHARS}-{MAX_CHARS:,} chars", "rows": with_text},
            {"step": "after dedupe on (title, description)", "rows": len(eligible)},
            {"step": f"random sample (random.Random({seed}))", "rows": kept},
        ],
        "company_names_from": "postings.csv" if has_company_name else ("companies.csv" if company_names else "none"),
        "fields_with_urls_emails_phones_removed": scrubbed_rows,
        "input_file": src.name,
        "input_bytes": src.stat().st_size,
        "input_sha256": _sha256(src),
        "columns": OUT_COLS,
        "note": "Real postings, sampled and cleaned (URLs, emails and phone numbers removed).",
    }
    (out_dir / "sample_info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    info["_seconds"] = round(time.time() - t0, 1)
    info["_out_csv"] = out_csv
    return info


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description="Make postings_sample.csv.gz + sample_info.json from Kaggle postings.csv")
    ap.add_argument("postings_csv", type=Path, help="path to postings.csv, e.g. ~/Downloads/postings.csv")
    ap.add_argument("--out-dir", type=Path, default=None, help="where to write the two files (default: next to postings.csv)")
    ap.add_argument("--n", type=int, default=3000, help="number of postings (default 3000)")
    ap.add_argument("--seed", type=int, default=42, help="random seed (default 42)")
    ap.add_argument("--companies", type=Path, default=None,
                    help="companies.csv, only needed if postings.csv has no company_name column")
    args = ap.parse_args(argv)

    src = args.postings_csv.expanduser().resolve()
    if not src.is_file():
        print(f"Can't find {src}. Check the path (tip: drag the file into Terminal).", file=sys.stderr)
        return 1
    out_dir = (args.out_dir or src.parent).expanduser().resolve()
    companies = args.companies.expanduser().resolve() if args.companies else src.parent / "companies" / "companies.csv"

    print(f"Reading {src} ({src.stat().st_size / 1e6:,.0f} MB) - this takes a minute or two...")
    info = make_sample(src, out_dir, args.n, args.seed, companies)
    for step in info["row_counts"]:
        print(f"  {step['step']:45s} {step['rows']:>9,}")
    print(f"  company names from: {info['company_names_from']}")
    out_csv = info["_out_csv"]
    print(f"Wrote {out_csv} ({out_csv.stat().st_size / 1e6:.1f} MB)")
    print(f"Wrote {out_dir / 'sample_info.json'}")
    print(f"Done in {info['_seconds']} s.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
