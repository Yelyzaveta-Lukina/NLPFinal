"""build.py on 20 fixture postings (pipeline-engineer contract)."""

import json
import math
import re
from pathlib import Path

from jsonschema import Draft202012Validator

import build
import text_cleaning as TC  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"\(\d{3}\)\s?\d{3}[\s.-]\d{4}|\b\d{3}[\s.-]\d{3}[\s.-]\d{4}\b")


def test_every_file_written_and_valid(built_site):
    for name in build.DATA_FILES:
        data = json.loads((built_site / "data" / f"{name}.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "schemas" / f"{name}.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        errors = [e.message for e in Draft202012Validator(schema).iter_errors(data)]
        assert not errors, (name, errors[:3])


def _numbers(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            yield from _numbers(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _numbers(v)
    elif isinstance(obj, float):
        yield obj


def test_no_nan_no_personal_data_and_small(built_site):
    total = 0
    for f in (built_site / "data").glob("*.json"):
        text = f.read_text(encoding="utf-8")
        total += len(text.encode())
        assert not any(math.isnan(x) or math.isinf(x) for x in _numbers(json.loads(text)))
        assert not EMAIL.search(text) and not PHONE.search(text), f.name
    for f in (built_site / "examples").glob("*.html"):
        text = f.read_text(encoding="utf-8")
        assert not EMAIL.search(text) and not PHONE.search(text), f.name
    assert total < 1_000_000


def test_meta_and_counts(built_site):
    meta = json.loads((built_site / "data" / "meta.json").read_text(encoding="utf-8"))
    assert meta["schema_version"] == 1 and meta["n_postings"] == 20
    assert meta["nltk_version"] == "3.9.4" and meta["spacy_model"] == "en_core_web_sm 3.8.0"
    skills = json.loads((built_site / "data" / "top_skills.json").read_text(encoding="utf-8"))
    assert skills == sorted(skills, key=lambda r: (-r["n_postings"], r["id"]))
    assert all(r["pct"] == round(100 * r["n_postings"] / 20, 1) for r in skills)


def test_browser_assets_copied(built_site):
    import zipfile

    for rel in ("patterns/skills.jsonl", "patterns/job_titles.jsonl", "patterns/skill_meta.json",
                "py/analyzer.py", "py/text_cleaning.py"):
        assert (built_site / rel).is_file(), rel
    names = set(zipfile.ZipFile(built_site / "nltk_data.zip").namelist())
    assert {"corpora/stopwords.zip", "tokenizers/punkt_tab.zip", "sentiment/vader_lexicon.zip"} <= names
    assert (built_site / "nltk_data.zip").stat().st_size < 300_000


def test_build_is_deterministic(built_site, tmp_path):
    rc = build.main(["--input", str(ROOT / "tests" / "fixtures" / "postings.csv"), "--out", str(tmp_path)])
    assert rc == 0
    for f in (built_site / "data").glob("*.json"):
        if f.name != "meta.json":
            assert f.read_text(encoding="utf-8") == (tmp_path / "data" / f.name).read_text(encoding="utf-8"), f.name


def test_committed_sample_is_labelled():
    info = json.loads((ROOT / "data" / "sample_info.json").read_text(encoding="utf-8"))
    assert info["kind"] in {"synthetic-demo", "kaggle-sample"}


def test_committed_sample_is_the_real_kaggle_sample():
    """data/ holds the real 3,000-posting Kaggle sample, clean of personal data."""
    import csv
    import gzip

    info = json.loads((ROOT / "data" / "sample_info.json").read_text(encoding="utf-8"))
    assert info["kind"] == "kaggle-sample" and info["n_rows"] == 3000 and info["seed"] == 42
    assert info["source"] == "https://www.kaggle.com/datasets/arshkon/linkedin-job-postings"
    csv.field_size_limit(10**9)
    with gzip.open(ROOT / "data" / "postings_sample.csv.gz", "rt", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 3000 and list(rows[0]) == info["columns"]
    for r in rows:
        text = r["description"] + " " + r["skills_desc"]
        assert not (TC._EMAIL.search(text) or TC._PHONE.search(text) or TC._URL.search(text)), r["job_id"]
