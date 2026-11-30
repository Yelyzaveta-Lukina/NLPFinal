"""scripts/make_sample.py: standalone (stdlib only), deterministic, privacy-safe, build-compatible."""

from __future__ import annotations

import csv
import gzip
import hashlib
import importlib.util
import io
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "make_sample.py"
sys.path.insert(0, str(ROOT / "pipeline"))
import text_cleaning as TC  # noqa: E402

LONG = ("We are looking for a Data Analyst with strong SQL, Python and Tableau skills. "
        "You will build dashboards, partner with stakeholders and own project management. ") * 3


def _load_script():
    spec = importlib.util.spec_from_file_location("make_sample", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_postings(path: Path, n: int, company_name_col: bool) -> None:
    cols = ["job_id", "company_id", "title", "description", "max_salary", "location",
            "skills_desc", "formatted_experience_level", "formatted_work_type", "remote_allowed",
            "listed_time", "views"]
    if company_name_col:
        cols.insert(1, "company_name")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for i in range(n):
            desc = f"Posting {i}.\n{LONG}\nApply: jobs{i}@example.com, call (555) 123-{i % 10000:04d}, see https://example.com/j/{i}"
            row = {"job_id": str(3900000000 + i), "company_id": f"{1000 + i % 7}.0", "title": f"Data Analyst {i % 50}",
                   "description": desc, "max_salary": "", "location": "Austin, Texas" if i % 3 else "Remote",
                   "skills_desc": "Contact hr@example.org" if i % 5 == 0 else "",
                   "formatted_experience_level": "Entry level", "formatted_work_type": "Full-time",
                   "remote_allowed": "1.0" if i % 3 == 0 else "", "listed_time": "1713397508000", "views": "5"}
            if company_name_col:
                row["company_name"] = f"Company {i % 7}"
            w.writerow(row)
        # rows that must be filtered out: duplicate, too short, no title
        dup = {c: "" for c in cols}
        dup.update({"job_id": "1", "title": "Data Analyst 1", "description": f"Posting 1.\n{LONG}\nApply: jobs1@example.com, call (555) 123-0001, see https://example.com/j/1"})
        w.writerow(dup)
        w.writerow({**{c: "" for c in cols}, "job_id": "2", "title": "Short", "description": "Too short."})
        w.writerow({**{c: "" for c in cols}, "job_id": "3", "title": "", "description": LONG})


def _read_sample(path: Path) -> list[dict]:
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _run(script: Path, *args: str) -> subprocess.CompletedProcess:
    # -I: isolated mode (no site-packages, no cwd on sys.path) proves stdlib-only.
    return subprocess.run([sys.executable, "-I", str(script), *args], capture_output=True, text=True, check=True)


@pytest.fixture()
def lone_script(tmp_path: Path) -> Path:
    """The script copied alone into an empty folder, as the user will download it."""
    d = tmp_path / "Downloads"
    d.mkdir()
    return Path(shutil.copy(SCRIPT, d / "make_sample.py"))


def test_imports_only_stdlib():
    src = SCRIPT.read_text(encoding="utf-8")
    imported = {line.split()[1].split(".")[0] for line in src.splitlines()
                if line.startswith(("import ", "from ")) and not line.startswith("from __future__")}
    assert imported <= set(sys.stdlib_module_names), imported - set(sys.stdlib_module_names)


def test_privacy_and_location_rules_match_build():
    m = _load_script()
    for name in ("_URL", "_EMAIL", "_PHONE"):
        assert getattr(m, name).pattern == getattr(TC, name).pattern, name
    assert m._STATES == TC._STATES
    samples = ["Email a.b@x.io or call +1 (555) 123-4567, www.x.com/apply", "Pay $555-123-4567?", "plain",
               "Work 310-555-1234www.apolisrises.com"]   # phone hides a URL (found in real data)
    for s in samples:
        assert m.scrub_personal_data(s) == TC.scrub_personal_data(s)
    for loc in ["New York, New York", "Remote (US)", "", None, "Austin, TX", "United States"]:
        assert m.normalize_location(loc) == TC.normalize_location(loc)


def test_sample_end_to_end(lone_script: Path, tmp_path: Path):
    src = lone_script.parent / "postings.csv"
    _write_postings(src, 120, company_name_col=False)
    comp = lone_script.parent / "companies"
    comp.mkdir()
    with open(comp / "companies.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["company_id", "name", "description"])
        for k in range(7):
            w.writerow([str(1000 + k), f"Acme {k}", "x"])

    res = _run(lone_script, str(src), "--n", "50")
    assert "Wrote" in res.stdout
    out = lone_script.parent / "postings_sample.csv.gz"
    info = json.loads((lone_script.parent / "sample_info.json").read_text(encoding="utf-8"))

    rows = _read_sample(out)
    assert len(rows) == 50 == info["n_rows"]
    assert list(rows[0]) == info["columns"]
    assert "views" not in rows[0] and "max_salary" not in rows[0]
    assert info["kind"] == "kaggle-sample" and info["seed"] == 42
    assert [s["rows"] for s in info["row_counts"]] == [123, 121, 120, 50]
    assert info["company_names_from"] == "companies.csv"
    assert all(r["company_name"].startswith("Acme ") for r in rows)
    assert {r["location"] for r in rows} <= {"Austin, TX", "Remote"}
    for r in rows:
        text = r["description"] + r["skills_desc"]
        assert not TC._EMAIL.search(text) and not TC._PHONE.search(text) and not TC._URL.search(text)
        assert "\n" in r["description"]            # multi-line text survived the round trip
    assert info["input_sha256"] == hashlib.sha256(src.read_bytes()).hexdigest()

    # deterministic: same input + seed -> byte-identical gzip
    first = out.read_bytes()
    _run(lone_script, str(src), "--n", "50")
    assert out.read_bytes() == first
    _run(lone_script, str(src), "--n", "50", "--seed", "7")
    assert out.read_bytes() != first


def test_company_name_column_used_when_present(lone_script: Path):
    src = lone_script.parent / "postings.csv"
    _write_postings(src, 30, company_name_col=True)
    _run(lone_script, str(src), "--n", "10", "--out-dir", str(lone_script.parent / "out"))
    info = json.loads((lone_script.parent / "out" / "sample_info.json").read_text(encoding="utf-8"))
    rows = _read_sample(lone_script.parent / "out" / "postings_sample.csv.gz")
    assert info["company_names_from"] == "postings.csv"
    assert all(r["company_name"].startswith("Company ") for r in rows)


def test_build_accepts_the_sample(lone_script: Path, tmp_path: Path):
    """The real build loads the script's output and labels it as Kaggle data."""
    src = lone_script.parent / "postings.csv"
    _write_postings(src, 40, company_name_col=True)
    data = tmp_path / "data"
    _run(lone_script, str(src), "--n", "20", "--out-dir", str(data))
    sys.path.insert(0, str(ROOT / "pipeline"))
    import build  # noqa: E402
    postings = build.load_postings(data / "postings_sample.csv.gz", None)
    assert len(postings) == 20
    assert build.sample_info(data / "postings_sample.csv.gz")["kind"] == "kaggle-sample"
    assert all(p["company"] and p["text"] for p in postings)


def test_clear_error_for_missing_file(lone_script: Path):
    res = subprocess.run([sys.executable, "-I", str(lone_script), str(lone_script.parent / "nope.csv")],
                         capture_output=True, text=True)
    assert res.returncode == 1 and "Can't find" in res.stderr


def test_rejects_wrong_csv(lone_script: Path):
    bad = lone_script.parent / "postings.csv"
    bad.write_text("a,b\n1,2\n", encoding="utf-8")
    res = subprocess.run([sys.executable, "-I", str(lone_script), str(bad)], capture_output=True, text=True)
    assert res.returncode != 0 and "missing column" in res.stderr


def test_scrub_removes_url_hidden_behind_phone():
    m = _load_script()
    out = m.scrub_personal_data("Work 310-555-1234www.apolisrises.com today")
    assert not TC._URL.search(out) and not TC._PHONE.search(out), out
