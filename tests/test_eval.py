"""Evaluation helpers (eval-analyst)."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("project_eval", ROOT / "eval" / "evaluate.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)


def test_parse_marked():
    g = E.parse_marked("[Python|SKILL] at [Google|ORG].")
    assert g == {"text": "Python at Google.", "entities": [[0, 6, "SKILL"], [10, 16, "ORG"]]}


def test_gold_jsonl_matches_marked_source():
    lines = [x for x in E.GOLD_MARKED.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")]
    gold = E.load_gold()
    assert [g["text"] for g in gold] == [E.parse_marked(x)["text"] for x in lines]
    for g in gold:
        for s, e, lab in g["entities"]:
            assert lab in E.LABELS and 0 <= s < e <= len(g["text"])


def test_prf():
    assert E._prf(8, 2, 0) == {"p": 0.8, "r": 1.0, "f": 0.889, "tp": 8, "fp": 2, "fn": 0}


def test_ruler_before_beats_after(built_site):
    ev = json.loads((built_site / "data" / "eval.json").read_text(encoding="utf-8"))
    assert ev["spacy_ruler_before_ner"]["micro"]["f"] > ev["spacy_ruler_after_ner"]["micro"]["f"]
