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
import os
from collections import Counter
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
from text_cleaning import _STATES, normalize_location  # noqa: E402

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from analyzer.analyzer import NON_SKILL_PHRASES, is_boilerplate_sentence, stop_words  # noqa: E402

MODEL = "en_core_web_sm"
RULER_CONFIG = {"phrase_matcher_attr": "LOWER", "overwrite_ents": True}
PATTERN_FILES = ("skills.jsonl", "job_titles.jsonl")

GENERIC = {"experience", "knowledge", "ability", "skill", "year", "team", "role", "candidate",
           "opportunity", "work", "company", "position", "job", "benefit", "requirement", "applicant",
           "employer", "employment", "consideration", "regard", "status", "degree", "field", "people",
           "customer", "product", "project", "feature", "process", "result", "practice", "colleague",
           "partner", "stakeholder", "solution", "time", "country", "anywhere", "part", "way",
           # heads of section headings / EEO wording seen in the real Kaggle sample
           "description", "summary", "title", "duty", "qualification", "qualifications", "responsibility",
           "member", "environment", "policy", "need", "law", "origin", "orientation", "value", "trend",
           "manner", "level", "range", "record", "schedule", "attitude", "player", "information", "date",
           "area", "basis", "setting", "requirements", "diploma", "identity", "expression", "veteran",
           "duties", "pay", "location", "type", "leader", "impact", "variety", "culture", "package", "balance",
           "growth", "salary", "posting", "school", "list", "standard", "understanding", "supervision", "task",
           "meeting", "expertise", "workplace", "benefits", "compensation", "career", "mission", "vision",
           "starter", "self", "world", "industry", "organization", "service", "support", "goal", "plan",
           "id", "category", "function", "details", "education", "overview", "rate", "period", "set",
           "completion", "workforce", "quality", "priority", "problem", "objective", "unit"}
INTENSIFIERS = {"strong", "excellent", "solid", "good", "proven", "great", "new", "existing", "clear",
                "real", "senior", "junior", "related", "equivalent", "practical", "minimum", "professional",
                "hands", "-", "end", "nice"}
# Head words whose en_core_web_sm lemma is wrong for job ads ("data" -> "datum").
KEEP_SURFACE = {"data", "analytics", "sales", "logistics", "operations", "systems", "services"}
# ORG false positives seen on job ads (degree names, headings, benefit acronyms), lowercase.
# The second half was found in the real Kaggle sample (top NER ORGs, Nov 2026).
ORG_STOP = {"bachelor", "master", "computer science", "overtime", "mathematics", "statistics", "phd",
            "eeo", "benefits", "about us", "remote", "hybrid", "nice",
            "dental", "vision", "pto", "ged", "eoe", "additional information", "company", "ability", "llc",
            "inc", "healthcare", "physical requirements", "operations", "bachelor's degree", "bachelor’s degree",
            "ppe", "oversee", "state", "hsa", "ada", "fsa", "hr", "it", "us", "usa", "the company", "life",
            "medical", "job description", "responsibilities", "qualifications", "requirements", "position summary",
            "company description", "job summary", "equal opportunity employer", "eeo/aa", "aa/eoe", "ehs",
            "covid-19", "covid", "department", "board", "human resources", "finance", "accounting", "marketing",
            "sales", "engineering", "legal", "compliance", "quality", "safety", "training", "management",
            "working conditions", "key responsibilities", "information technology", "business administration",
            "school of nursing", "controller", "medicare", "medicaid", "talent services", "linkedin",
            "electrical engineering", "mechanical engineering", "business unit", "board of directors"}
# Last words that mark a section heading, not a company ("Working Conditions").
ORG_HEADING_TAILS = {"conditions", "responsibilities", "requirements", "qualifications", "summary", "overview",
                     "description", "duties", "benefits", "information", "skills", "experience", "education"}
# Country / region spellings normalized for the Locations chart.
COUNTRY_ALIASES = {"us": "United States", "u.s.": "United States", "usa": "United States",
                   "u.s.a.": "United States", "united states": "United States",
                   "united states of america": "United States", "america": "United States"}
US_STATE_NAMES = {name.title() for name in _STATES} | set(_STATES.values())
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


TITLE_ONLY_FILE = "title_only.jsonl"


def build_title_nlp(patterns_dir: Path) -> Language:
    """Tokenizer + EntityRuler only, for short title strings (fast).

    Adds ``title_only.jsonl``: words that are clearly job titles in a title field
    but ambiguous in running text ("driver", "server", "cook", "controller"), and
    broad role families ("other-manager", "other-engineer", ...) used as a fallback.
    """
    nlp = spacy.blank("en")
    ruler = nlp.add_pipe("entity_ruler", config=RULER_CONFIG)
    extra = [json.loads(x) for x in (patterns_dir / TITLE_ONLY_FILE).read_text(encoding="utf-8").splitlines() if x.strip()]
    ruler.add_patterns([p for p in read_patterns(patterns_dir) if p["label"] == "JOB_TITLE"] + extra)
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


def normalize_company(name: str) -> str:
    """Key for comparing company names: lowercase, no punctuation or legal suffix."""
    key = re.sub(r"[^a-z0-9& ]+", " ", name.lower())
    key = re.sub(r"\b(inc|llc|ltd|corp|corporation|co|company|plc|lp|llp|group|the)\b", " ", key)
    return " ".join(key.split())


def organizations(doc: Doc, skill_words: set[str], employers: set[str] = frozenset()) -> list[str]:
    """ORG entities that look like real companies.

    Drops skill words, headings and benefit words (``ORG_STOP``) and short
    acronyms ("PTO", "GED", "EOE") unless they match an employer in the dataset
    (``employers`` holds :func:`normalize_company` keys). Single-word names are
    checked again corpus-wide by :func:`keep_single_word_orgs` in the build.
    """
    out = []
    for ent in doc.ents:
        if ent.label_ != "ORG":
            continue
        name = _clean_org(ent.text)
        low = name.lower()
        if (len(name) < 2 or low in skill_words or low.removesuffix("s") in skill_words
                or low in ORG_STOP or _STATE_ABBR.match(name)
                or ent[0].pos_ == "VERB" or "," in name or is_boilerplate_sentence(ent.sent.text)):
            continue
        key = normalize_company(name)
        if not key:
            continue
        if key in employers:
            out.append(name)
            continue
        words = [t for t in ent if t.is_alpha]
        if not words or all(t.lower_ in stop_words() or t.lower_ in GENERIC for t in words):
            continue
        if re.fullmatch(r"[A-Z0-9&]{2,5}", name):  # bare acronym that isn't an employer
            continue
        if words[-1].lower_ in ORG_HEADING_TAILS:  # "Working Conditions", "Key Responsibilities"
            continue
        out.append(name)
    return out


def keep_single_word_orgs(names: Iterable[str], texts: Iterable[str], employers: set[str],
                          max_lower_ratio: float = 0.2) -> set[str]:
    """Single-word ORG names that behave like proper names in the corpus.

    A company name ("Microsoft", "Pfizer") is almost never written in lowercase;
    NER false positives on job ads are common words ("Dental" ~ "dental",
    "Company" ~ "company"). Keep a single-word name if it is an employer or its
    lowercase form occurs at most ``max_lower_ratio`` times as often as the
    capitalized form. Multi-word names are always kept.
    """
    singles = {n for n in names if len(n.split()) == 1 and normalize_company(n) not in employers}
    if not singles:
        return set(names)
    # one pass over the corpus: case-sensitive word counts (O(corpus), not O(names x corpus))
    counts: Counter[str] = Counter()
    for text in texts:
        counts.update(re.findall(r"[A-Za-z][\w&.+-]*[A-Za-z0-9]|[A-Za-z]", text))
    keep = set(names) - singles
    for name in singles:
        cap, low = counts[name], counts[name.lower()] if name != name.lower() else 0
        if cap and low <= max_lower_ratio * cap:
            keep.add(name)
    return keep


def _is_state(text: str) -> bool:
    return text in US_STATE_NAMES or text.title() in US_STATE_NAMES


def locations(doc: Doc, skill_words: set[str] = frozenset(), employers: set[str] = frozenset()) -> list[str]:
    """GPE/LOC entities, normalized.

    "Austin, Texas" / "Seattle, WA" are merged only when the second part is a US
    state and the first isn't (lists like "US, Canada" or "AI, ML" stay apart).
    Country spellings become "United States"; pronouns ("Us"), skill words,
    employer names and stray 2-3 letter acronyms are dropped.
    """
    ents = [e for e in doc.ents if e.label_ in {"GPE", "LOC"} and not is_boilerplate_sentence(e.sent.text)]
    out, skip = [], set()
    for i, ent in enumerate(ents):
        if i in skip:
            continue
        first = re.sub(r"^the\s+", "", ent.text.strip(), flags=re.I)
        low = first.lower()
        if low in COUNTRY_ALIASES:
            out.append(COUNTRY_ALIASES[low])
            continue
        if (low in stop_words() or low in skill_words or low in ORG_STOP
                or normalize_company(first) in employers or re.fullmatch(r"[A-Z]{2,3}", first)):
            continue  # a bare 2-3 letter code is ambiguous alone ("MD" is usually the degree)
        text = first
        after = doc[ent.end + 1] if ent.end + 1 < len(doc) else None
        if ent.end < len(doc) and doc[ent.end].text == "," and after is not None and not _is_state(first):
            nxt = ents[i + 1] if i + 1 < len(ents) else None
            if nxt is not None and nxt.start == ent.end + 1 and _is_state(nxt.text):
                text, _ = f"{first}, {nxt.text}", skip.add(i + 1)
            elif _STATE_ABBR.match(after.text) and _is_state(after.text):
                text = f"{first}, {after.text}"
        out.append(normalize_location(text))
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
        if (2 <= len(toks) <= 4 and words[-1] not in GENERIC and phrase not in GENERIC
                and phrase not in NON_SKILL_PHRASES
                and not any(" ".join(words[i:i + 2]) in NON_SKILL_PHRASES for i in range(len(words) - 1))):
            out.append(phrase)
    return out


def extract(doc: Doc, skill_words: set[str], employers: set[str] = frozenset()) -> dict:
    """Everything the build needs from one processed posting."""
    skills, titles = [], []
    for ent in doc.ents:
        if ent.label_ == "SKILL":
            skills.append({"id": ent.ent_id_, "start": ent.start_char, "end": ent.end_char,
                           "level": requirement_level(ent)})
        elif ent.label_ == "JOB_TITLE":
            titles.append({"id": ent.ent_id_, "start": ent.start_char, "end": ent.end_char})
    phrases = {p for chunk in doc.noun_chunks for p in chunk_candidates(chunk)}
    return {"skills": skills, "titles": titles, "orgs": organizations(doc, skill_words, employers),
            "locations": locations(doc, skill_words, employers), "noun_phrases": phrases}


def n_processes() -> int:
    """Worker processes for ``nlp.pipe``: env ``SPACY_N_PROCESS`` or min(4, CPUs).

    Measured on 300 real postings (4 CPUs): 1 -> 20.6 s, 2 -> 12.2 s, 4 -> 10.6 s,
    with byte-identical results. Set SPACY_N_PROCESS=1 if a build runs out of memory.
    """
    env = os.environ.get("SPACY_N_PROCESS", "").strip()
    if env.isdigit() and int(env) > 0:
        return int(env)
    return max(1, min(4, os.cpu_count() or 1))


def process(nlp: Language, items: Iterable[tuple[str, dict]], batch_size: int = 64,
            n_process: int | None = None) -> Iterator[tuple[Doc, dict]]:
    """``nlp.pipe(..., as_tuples=True)`` keeps each posting's context with its Doc.

    ``n_process`` > 1 uses spaCy's multiprocessing (https://spacy.io/usage/processing-pipelines).
    """
    n = n_process or n_processes()
    yield from nlp.pipe(items, as_tuples=True, batch_size=batch_size, n_process=n)


def title_id(title_nlp: Language, title: str) -> str | None:
    """JOB_TITLE id for a title string: the first specific title, else the first
    role family ("other-manager"), else None."""
    ids = [ent.ent_id_ for ent in title_nlp(title).ents if ent.label_ == "JOB_TITLE"]
    specific = [i for i in ids if not i.startswith("other-")]
    return (specific or ids or [None])[0]


def render_example(doc: Doc, title: str) -> str:
    """displaCy entity markup (HTML fragment, text is escaped by displaCy)."""
    doc.user_data["title"] = title
    return displacy.render(doc, style="ent", page=False, minify=True,
                           options={"ents": list(DISPLACY_COLORS), "colors": DISPLACY_COLORS})
