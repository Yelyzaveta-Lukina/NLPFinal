"""Shared fixtures (owned by test-engineer)."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "pipeline", ROOT / "tests"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

FIXTURE_CSV = ROOT / "tests" / "fixtures" / "postings.csv"
STATIC = ("index.html", "resources.html", "css", "js", "vendor")


@pytest.fixture(scope="session")
def nltk_ready():
    from analyzer import analyzer as A

    A.init(str(ROOT / "nltk_data"))
    return A


@pytest.fixture(scope="session")
def nlp():
    """en_core_web_sm + EntityRuler before ner (slow to load: once per session)."""
    import nlp_spacy

    return nlp_spacy.build_nlp(ROOT / "patterns")


@pytest.fixture(scope="session")
def built_site(tmp_path_factory, nltk_ready):
    """Run build.py on the 20 fixture postings into a temp site/ with the static files copied in."""
    import build

    out = tmp_path_factory.mktemp("site")
    for name in STATIC:
        src = ROOT / "site" / name
        (shutil.copytree if src.is_dir() else shutil.copyfile)(src, out / name)
    rc = build.main(["--input", str(FIXTURE_CSV), "--out", str(out)])
    assert rc == 0, "build.py failed on the fixture postings"
    return out
