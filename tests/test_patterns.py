"""Pattern files (taxonomy-curator's patterns/)."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def load(name):
    return [json.loads(x) for x in (ROOT / "patterns" / name).read_text(encoding="utf-8").splitlines() if x.strip()]


def test_jsonl_valid_and_labelled():
    for name, label in (("skills.jsonl", "SKILL"), ("job_titles.jsonl", "JOB_TITLE")):
        rows = load(name)
        assert rows
        for r in rows:
            assert set(r) == {"label", "pattern", "id"}
            assert r["label"] == label
            assert KEBAB.match(r["id"]), r


def test_phrases_lowercase_and_unique_across_files():
    phrases = [r["pattern"] for n in ("skills.jsonl", "job_titles.jsonl") for r in load(n) if isinstance(r["pattern"], str)]
    assert all(p == p.lower() for p in phrases)
    assert len(phrases) == len(set(phrases)), "a phrase appears twice"


def test_ids_have_meta():
    meta = json.loads((ROOT / "patterns" / "skill_meta.json").read_text(encoding="utf-8"))
    assert {r["id"] for r in load("skills.jsonl")} == set(meta["skills"])
    assert {r["id"] for r in load("job_titles.jsonl")} == set(meta["job_titles"])
    assert all({"name", "category"} <= set(v) for v in meta["skills"].values())


def test_every_token_pattern_skill_has_phrase_alias():
    rows = load("skills.jsonl")
    phrase_ids = {r["id"] for r in rows if isinstance(r["pattern"], str)}
    token_ids = {r["id"] for r in rows if isinstance(r["pattern"], list)}
    assert token_ids <= phrase_ids, token_ids - phrase_ids


def test_ambiguous_words_not_bare_phrases():
    phrases = {r["pattern"] for r in load("skills.jsonl") if isinstance(r["pattern"], str)}
    assert not phrases & {"go", "r", "swift", "spring", "excel", "rust", "rails"}
