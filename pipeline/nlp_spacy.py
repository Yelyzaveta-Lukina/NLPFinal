"""spaCy extraction for the build (pipeline/build.py). Never runs in the browser.

Owned by spacy-expert. Model: ``en_core_web_sm`` 3.8.0 (wheel URL in
``requirements.txt``).

What spaCy does here:
- EntityRuler placed **before** ``ner`` (``phrase_matcher_attr="LOWER"``,
  ``overwrite_ents=True``) with ``patterns/skills.jsonl`` and
  ``patterns/job_titles.jsonl`` -> SKILL and JOB_TITLE entities, so NER can't
  mislabel ``SQL`` as ORG or ``Python`` as PERSON.
- Statistical NER -> companies (``ORG``) and locations (``GPE``/``LOC``),
  merging "Austin, Texas" and "Seattle, WA".
- Noun chunks -> candidate skill phrases (lemmatize only the head word:
  ``en_core_web_sm`` lemmatizes "data" -> "datum").
- Sentence context (lemmas) -> required / preferred / unspecified per skill.
- ``displacy.render`` (not ``serve``) -> static HTML examples.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Iterable, Iterator

import spacy
from spacy import displacy
from spacy.language import Language
from spacy.tokens import Doc, Span

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "pipeline") not in sys.path:
    sys.path.insert(0, str(ROOT / "pipeline"))
from text_cleaning import normalize_location  # noqa: E402

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from analyzer.analyzer import is_boilerplate_sentence  # noqa: E402

MODEL = "en_core_web_sm"
RULER_CONFIG = {"phrase_matcher_attr": "LOWER", "overwrite_ents": True}
PATTERN_FILES = ("skills.jsonl", "job_titles.jsonl")

GENERIC = {"experience", "knowledge", "ability", "skill", "year", "team", "role", "candidate",
           "opportunity", "work", "company", "position", "job", "benefit", "requirement", "applicant",
           "employer", "employment", "consideration", "regard", "status", "degree", "field", "people",
           "customer", "product", "project", "feature", "process", "result", "practice", "colleague",
           "partner", "stakeholder", "solution", "time", "country", "anywhere", "part", "way"}
INTENSIFIERS = {"strong", "excellent", "solid", "good", "proven", "great", "new", "existing", "clear",
                "real", "senior", "junior", "related", "equivalent", "practical", "minimum", "professional",
                "hands", "-", "end", "nice"}
# Head words whose en_core_web_sm lemma is wrong for job ads ("data" -> "datum").
KEEP_SURFACE = {"data", "analytics", "sales", "logistics", "operations", "systems", "services"}
# ORG false positives seen on job ads (degree names, headings), lowercase.
ORG_STOP = {"bachelor", "master", "computer science", "overtime", "mathematics", "statistics", "phd",
            "eeo", "benefits", "about us", "remote", "hybrid", "nice"}
PREF = {"plus", "prefer", "preferred", "bonus", "desirable", "nice", "ideally", "familiarity", "exposure"}
REQ = {"require", "required", "must", "need", "minimum", "mandatory", "essential"}
_YEARS = re.compile(r"\b\d+\s*\+?\s*(?:years?|yrs?)\b", re.I)
_STATE_ABBR = re.compile(r"^[A-Z]{2}$")

DISPLACY_COLORS = {  # Okabe-Ito colorblind-safe palette, light tints for text contrast
    "SKILL": "#9ad0f5", "JOB_TITLE": "#f5c77e", "ORG": "#b7e4c7", "GPE": "#e7b8d8", "LOC": "#e7b8d8",
}


def read_patterns(patterns_dir: Path) -> list[dict]:
    """All EntityRuler patterns from the shared JSONL files."""
    out = []
    for name in PATTERN_FILES:
        for line in (patterns_dir / name).read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.append(json.loads(line))
    return out


def build_nlp(patterns_dir: Path, ruler_position: str = "before", overwrite_ents: bool = True) -> Language:
    """Load en_core_web_sm and add the EntityRuler before (default) or after ``ner``.

    ``ruler_position="after", overwrite_ents=False`` is the ablation baseline
    (NER keeps its own guesses), used only by the evaluation.
    """
    nlp = spacy.load(MODEL)
    where = {"before": "ner"} if ruler_position == "before" else {"after": "ner"}
    config = {**RULER_CONFIG, "overwrite_ents": overwrite_ents}
    ruler = nlp.add_pipe("entity_ruler", config=config, **where)
    ruler.add_patterns(read_patterns(patterns_dir))
    return nlp


def build_title_nlp(patterns_dir: Path) -> Language:
    """Tokenizer + EntityRuler only, for short title strings (fast)."""
    nlp = spacy.blank("en")
    ruler = nlp.add_pipe("entity_ruler", config=RULER_CONFIG)
    ruler.add_patterns([p for p in read_patterns(patterns_dir) if p["label"] == "JOB_TITLE"])
    return nlp


def requirement_level(ent: Span) -> str:
    """'preferred' / 'required' / 'unspecified' from the skill's sentence."""
    sent = ent.sent
    lemmas = {t.lemma_.lower() for t in sent} | {t.lower_ for t in sent}
    if lemmas & PREF or "nice to have" in sent.text.lower():
        return "preferred"
    if lemmas & REQ or _YEARS.search(sent.text):
        return "required"
    return "unspecified"


def _clean_org(text: str) -> str:
    text = re.sub(r"^(?:the)\s+", "", text.strip(), flags=re.I)
    return re.sub(r"[\s,.;:]+$", "", re.sub(r"'s$", "", text))


def organizations(doc: Doc, skill_words: set[str]) -> list[str]:
    """ORG entities, minus anything that is really a skill or title word."""
    out = []
    for ent in doc.ents:
        if ent.label_ != "ORG":
            continue
        name = _clean_org(ent.text)
        if (len(name) < 2 or name.lower() in skill_words or name.lower() in ORG_STOP
                or _STATE_ABBR.match(name) or ent[0].pos_ == "VERB" or "," in name):
            continue
        out.append(name)
    return out


def locations(doc: Doc) -> list[str]:
    """GPE/LOC entities; "Austin, Texas" and "Seattle, WA" merged, then normalized."""
    ents = [e for e in doc.ents if e.label_ in {"GPE", "LOC"}]
    out, skip = [], set()
    for i, ent in enumerate(ents):
        if i in skip:
            continue
        text = ent.text
        comma = doc[ent.end] if ent.end < len(doc) else None
        after = doc[ent.end + 1] if ent.end + 1 < len(doc) else None
        if comma is not None and comma.text == "," and after is not None:
            nxt = ents[i + 1] if i + 1 < len(ents) else None
            if nxt is not None and nxt.start == ent.end + 1:
                text, _ = f"{ent.text}, {nxt.text}", skip.add(i + 1)
            elif _STATE_ABBR.match(after.text):
                text = f"{ent.text}, {after.text}"
        out.append(normalize_location(re.sub(r"^the\s+", "", text, flags=re.I)))
    return out


def chunk_candidates(chunk: Span) -> list[str]:
    """Noun chunk -> cleaned candidate skill phrases (knowledge/spacy-expert/noun-chunks.md)."""
    if chunk.ents:  # already an entity (SKILL, JOB_TITLE, ORG, GPE...) -> covered elsewhere
        return []
    if is_boilerplate_sentence(chunk.sent.text):  # EEO / benefits text
        return []
    parts, cur = [], []
    for t in chunk:
        if t.dep_ == "cc":
            parts.append(cur)
            cur = []
        else:
            cur.append(t)
    parts.append(cur)
    out = []
    for toks in parts:
        toks = [t for t in toks if t.pos_ not in {"DET", "PRON", "NUM", "VERB", "AUX"} and not t.is_stop
                and not t.is_punct and t.lower_ not in INTENSIFIERS and t.is_alpha]
        if not toks:
            continue
        # lemmatize only the head (last) word: "data" must not become "datum"
        head = toks[-1]
        words = [t.lower_ for t in toks[:-1]] + [head.lower_ if head.lower_ in KEEP_SURFACE else head.lemma_.lower()]
        phrase = " ".join(words)
        if len(toks) >= 2 and len(toks) <= 4 and words[-1] not in GENERIC and phrase not in GENERIC:
            out.append(phrase)
    return out


def extract(doc: Doc, skill_words: set[str]) -> dict:
    """Everything the build needs from one processed posting."""
    skills, titles = [], []
    for ent in doc.ents:
        if ent.label_ == "SKILL":
            skills.append({"id": ent.ent_id_, "start": ent.start_char, "end": ent.end_char,
                           "level": requirement_level(ent)})
        elif ent.label_ == "JOB_TITLE":
            titles.append({"id": ent.ent_id_, "start": ent.start_char, "end": ent.end_char})
    phrases = {p for chunk in doc.noun_chunks for p in chunk_candidates(chunk)}
    return {"skills": skills, "titles": titles, "orgs": organizations(doc, skill_words),
            "locations": locations(doc), "noun_phrases": phrases}


def process(nlp: Language, items: Iterable[tuple[str, dict]], batch_size: int = 64) -> Iterator[tuple[Doc, dict]]:
    """``nlp.pipe(..., as_tuples=True)`` keeps each posting's context with its Doc."""
    yield from nlp.pipe(items, as_tuples=True, batch_size=batch_size)


def title_id(title_nlp: Language, title: str) -> str | None:
    """First JOB_TITLE id found in a title string, or None."""
    for ent in title_nlp(title).ents:
        if ent.label_ == "JOB_TITLE":
            return ent.ent_id_
    return None


def render_example(doc: Doc, title: str) -> str:
    """displaCy entity markup (HTML fragment, text is escaped by displaCy)."""
    doc.user_data["title"] = title
    return displacy.render(doc, style="ent", page=False, minify=True,
                           options={"ents": list(DISPLACY_COLORS), "colors": DISPLACY_COLORS})
