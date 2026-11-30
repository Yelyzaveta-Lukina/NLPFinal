"""Evaluation of the NLP pipeline (eval-analyst). Writes ``site/data/eval.json`` via build.py.

Reference set: ``eval/gold.jsonl`` (generated from the hand-written markup in
``eval/gold_marked.txt`` by ``python eval/evaluate.py --make-gold``), labels
SKILL, JOB_TITLE, ORG, GPE as character offsets.

Reports (numbers come only from this code):
1. spaCy pipeline (EntityRuler before ``ner``): P/R/F per label with
   ``Scorer.score_spans(examples, "ents")`` (https://spacy.io/api/scorer).
2. Ablation: EntityRuler **after** ``ner`` without overwriting (NER keeps its guesses).
3. Browser stand-in (``analyzer.PhraseMatcher``, phrase patterns only) on SKILL/JOB_TITLE.
4. Collocations: precision@20 of each NLTK association measure, judged against
   the taxonomy phrases plus the hand-reviewed list in ``eval/phrase_judgments.json``.
5. Error lists (false positives / negatives) to route to the owners.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT, ROOT / "pipeline"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

LABELS = ("SKILL", "JOB_TITLE", "ORG", "GPE")
GOLD_MARKED = ROOT / "eval" / "gold_marked.txt"
GOLD = ROOT / "eval" / "gold.jsonl"
JUDGMENTS = ROOT / "eval" / "phrase_judgments.json"
_MARK = re.compile(r"\[([^\[\]|]+)\|([A-Z_]+)\]")


def parse_marked(line: str) -> dict:
    """'[Python|SKILL] is required.' -> {'text': 'Python is required.', 'entities': [[0, 6, 'SKILL']]}"""
    text, ents, pos = "", [], 0
    for m in _MARK.finditer(line):
        text += line[pos:m.start()]
        start = len(text)
        text += m.group(1)
        ents.append([start, len(text), m.group(2)])
        pos = m.end()
    text += line[pos:]
    return {"text": text, "entities": ents}


def make_gold() -> list[dict]:
    rows = []
    for line in GOLD_MARKED.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            rows.append({"id": len(rows) + 1, **parse_marked(line.strip())})
    GOLD.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return rows


def load_gold() -> list[dict]:
    return [json.loads(x) for x in GOLD.read_text(encoding="utf-8").splitlines() if x.strip()]


def _prf(tp: int, fp: int, fn: int) -> dict:
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return {"p": round(p, 3), "r": round(r, 3), "f": round(f, 3), "tp": tp, "fp": fp, "fn": fn}


def _spans(doc) -> set[tuple[int, int, str]]:
    return {(e.start_char, e.end_char, e.label_ if e.label_ != "LOC" else "GPE") for e in doc.ents
            if e.label_ in LABELS or e.label_ == "LOC"}


def score_pipeline(nlp, gold: list[dict]) -> tuple[dict, list[dict]]:
    """Scorer.score_spans on the four labels + set-based counts and error list."""
    from spacy.scorer import Scorer
    from spacy.tokens import Span
    from spacy.training import Example

    examples, errors = [], []
    counts = {lab: [0, 0, 0] for lab in LABELS}
    for g in gold:
        doc = nlp(g["text"])
        doc.ents = [Span(doc, e.start, e.end, label="GPE" if e.label_ == "LOC" else e.label_)
                    for e in doc.ents if e.label_ in LABELS or e.label_ == "LOC"]
        examples.append(Example.from_dict(doc, {"entities": [tuple(e) for e in g["entities"]]}))
        pred, gold_set = _spans(doc), {tuple(e) for e in g["entities"]}
        for lab in LABELS:
            p = {s for s in pred if s[2] == lab}
            t = {s for s in gold_set if s[2] == lab}
            counts[lab][0] += len(p & t)
            counts[lab][1] += len(p - t)
            counts[lab][2] += len(t - p)
        for s, e, lab in sorted(pred - gold_set):
            errors.append({"type": "fp", "label": lab, "text": g["text"][s:e], "id": g["id"]})
        for s, e, lab in sorted(gold_set - pred):
            errors.append({"type": "fn", "label": lab, "text": g["text"][s:e], "id": g["id"]})
    sc = Scorer.score_spans(examples, "ents")
    per_type = {lab: {k: round(v, 3) for k, v in sc["ents_per_type"].get(lab, {"p": 0, "r": 0, "f": 0}).items()}
                for lab in LABELS}
    tot = [sum(c[i] for c in counts.values()) for i in range(3)]
    return {"micro": _prf(*tot), "per_label": {lab: _prf(*counts[lab]) for lab in LABELS},
            "scorer": {"ents_p": round(sc["ents_p"] or 0, 3), "ents_r": round(sc["ents_r"] or 0, 3),
                       "ents_f": round(sc["ents_f"] or 0, 3), "per_type": per_type}}, errors


def score_browser(patterns_dir: Path, gold: list[dict]) -> dict:
    """The Pyodide analyzer's phrase matcher on SKILL and JOB_TITLE."""
    from analyzer.analyzer import PhraseMatcher

    m = PhraseMatcher.from_jsonl(*(Path(patterns_dir, f).read_text(encoding="utf-8")
                                   for f in ("skills.jsonl", "job_titles.jsonl")))
    counts = {lab: [0, 0, 0] for lab in ("SKILL", "JOB_TITLE")}
    for g in gold:
        pred = {(x["start"], x["end"], x["label"]) for x in m.find(g["text"])}
        for lab in counts:
            p = {s for s in pred if s[2] == lab}
            t = {tuple(e) for e in g["entities"] if e[2] == lab}
            counts[lab][0] += len(p & t)
            counts[lab][1] += len(p - t)
            counts[lab][2] += len(t - p)
    tot = [sum(c[i] for c in counts.values()) for i in range(3)]
    return {"micro": _prf(*tot), "per_label": {lab: _prf(*c) for lab, c in counts.items()}}


def score_collocations(measures: dict, patterns_dir: Path) -> dict:
    known = set()
    for f in ("skills.jsonl", "job_titles.jsonl"):
        for line in Path(patterns_dir, f).read_text(encoding="utf-8").splitlines():
            p = json.loads(line)["pattern"]
            if isinstance(p, str):
                known.add(p)
    judged = json.loads(JUDGMENTS.read_text(encoding="utf-8")) if JUDGMENTS.exists() else {"accept": [], "reject": []}
    accept = known | set(judged["accept"])
    out = {}
    for name, phrases in measures.items():
        top = phrases[:20]
        good = [p for p in top if p in accept]
        out[name] = {"precision_at_20": round(len(good) / len(top), 3) if top else 0.0, "n": len(top),
                     "not_skill_phrases": [p for p in top if p not in accept][:10]}
    return out


def evaluate(nlp, patterns_dir: Path, meta: dict, skill_phrases: list[dict], measures: dict) -> dict:
    """Everything that goes into site/data/eval.json."""
    from nlp_spacy import build_nlp

    gold = load_gold()
    before, errors = score_pipeline(nlp, gold)
    after_nlp = build_nlp(patterns_dir, ruler_position="after", overwrite_ents=False)
    after, _ = score_pipeline(after_nlp, gold)
    n_ents = sum(len(g["entities"]) for g in gold)
    return {
        "gold": {"n_examples": len(gold), "n_entities": n_ents,
                 "per_label": {lab: sum(1 for g in gold for e in g["entities"] if e[2] == lab) for lab in LABELS},
                 "note": ("40 hand-written snippets with deliberately hard cases + 40 sentences drawn at random "
                          "from the real Kaggle sample, all labelled by hand (eval/gold_marked.txt)."),
                 "n_real_sentences": sum(1 for g in gold if g["id"] > 40)},
        "spacy_ruler_before_ner": before,
        "spacy_ruler_after_ner": after,
        "browser_phrase_matcher": score_browser(patterns_dir, gold),
        "collocation_measures": score_collocations(measures, patterns_dir),
        "errors": errors[:40],
        "model_card": {"model": "en_core_web_sm 3.8.0", "ner_f_ontonotes": 0.84,
                       "note": "Reported on news-style OntoNotes 5; job ads are out of domain."},
    }


if __name__ == "__main__":
    if "--make-gold" in sys.argv:
        rows = make_gold()
        print(f"wrote {GOLD.relative_to(ROOT)}: {len(rows)} examples, {sum(len(r['entities']) for r in rows)} entities")
