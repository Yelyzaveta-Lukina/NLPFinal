"""NLTK corpus statistics for the build (pipeline/build.py).

Owned by nltk-expert. Builds on the browser-safe ``analyzer/analyzer.py`` so
the build and the browser use the same tokenizer settings, stopwords,
filler-word list, collocation recipe and VADER scoring.

What NLTK does here:
- ``FreqDist`` of skill ids with one ``set`` per posting = document frequency
  ("% of postings that mention X"); spaCy finds the skills, NLTK counts them.
- ``ConditionalFreqDist`` of (job title, skill) for "skills by job title".
- ``FreqDist`` document frequency of content words (stopwords + filler removed).
- Bigram/trigram collocations, per-sentence recipe, likelihood ratio.
- VADER sentiment per posting (mean of sentence scores).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Iterable

from nltk import ConditionalFreqDist, FreqDist

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "pipeline"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from analyzer import analyzer as A  # noqa: E402

NLTK_DATA = ROOT / "nltk_data"
MEASURES = ("likelihood_ratio", "pmi", "chi_sq", "raw_freq")


def init(nltk_data_dir: Path = NLTK_DATA) -> None:
    """Load NLTK data from the vendored folder only (never download)."""
    A.init(str(nltk_data_dir))


def posting_nltk(text: str) -> dict:
    """Per-posting NLTK pass on cleaned text: sentence token lists, content words, sentiment."""
    sents_text = A.sentence_texts(text)
    sents = [[t.lower() for t in A.word_tokenize(s) if t.isalpha()] for s in sents_text]
    return {"sentences": sents, "words": set(A.content_words(sents)), "sentiment": A.sentiment(sents_text)}


def document_frequency(sets: Iterable[Iterable[str]]) -> FreqDist:
    """FreqDist where each posting counts once per item."""
    return FreqDist(item for s in sets for item in set(s))


def pct(k: int, n: int) -> float:
    return round(100.0 * k / n, 1) if n else 0.0


def top_skills(skill_sets: list[set[str]], meta: dict, limit: int = 200) -> list[dict]:
    """Most in-demand skills: % of postings that mention each skill."""
    n = len(skill_sets)
    fd = document_frequency(skill_sets)
    rows = [{"id": sid, "name": meta[sid]["name"], "category": meta[sid]["category"],
             "n_postings": k, "pct": pct(k, n)} for sid, k in fd.items()]
    return sorted(rows, key=lambda r: (-r["n_postings"], r["id"]))[:limit]


def skills_by_title(pairs: Iterable[tuple[str, set[str]]], min_postings: int = 10, top: int = 10) -> dict:
    """``{title_id: [{id, pct}]}`` from a ConditionalFreqDist of (title, skill)."""
    pairs = list(pairs)
    n_by_title = FreqDist(t for t, _ in pairs)
    cfd = ConditionalFreqDist((t, s) for t, skills in pairs for s in set(skills))
    out = {}
    for title in sorted(cfd.conditions()):
        n = n_by_title[title]
        if n < min_postings:
            continue
        ranked = sorted(cfd[title].items(), key=lambda kv: (-kv[1], kv[0]))[:top]
        out[title] = [{"id": s, "pct": pct(k, n)} for s, k in ranked]
    return out


def top_words(word_sets: list[set[str]], limit: int = 40) -> list[dict]:
    """Most common content words by document frequency."""
    n = len(word_sets)
    fd = document_frequency(word_sets)
    ranked = sorted(fd.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]
    return [{"w": w, "n_postings": k, "pct": pct(k, n)} for w, k in ranked]


def company_ngrams(companies: Iterable[str | None], known: set[str]) -> set[str]:
    """Lowercase 2- and 3-word pieces of company names ("thermo fisher scientific"),
    minus taxonomy phrases (a company called "X Supply Chain" mustn't hide "supply chain")."""
    out: set[str] = set()
    for name in companies:
        words = re.findall(r"[a-z]+", (name or "").lower())
        for n in (2, 3):
            out.update(" ".join(words[i:i + n]) for i in range(len(words) - n + 1))
    return out - known


def skill_phrases(sentences: list[list[str]], known: set[str], min_freq: int = 5,
                  top_bigrams: int = 40, top_trigrams: int = 20,
                  companies: Iterable[str | None] = ()) -> list[dict]:
    """Corpus collocations (likelihood ratio). ``known`` = phrase patterns in the taxonomy.

    Excludes ``A.NON_SKILL_PHRASES`` and pieces of the postings' company names.
    """
    exclude = A.NON_SKILL_PHRASES | company_ngrams(companies, known)
    rows = []
    for n, top in ((2, top_bigrams), (3, top_trigrams)):
        for ng, score, freq in A.collocations(sentences, n=n, min_freq=min_freq, top=top, exclude=exclude):
            phrase = " ".join(ng)
            rows.append({"phrase": phrase, "n": n, "measure": "likelihood_ratio",
                         "score": round(score, 2), "freq": freq, "known_skill": phrase in known})
    return rows


def measure_comparison(sentences: list[list[str]], min_freq: int = 5, top: int = 20,
                       known: set[str] = frozenset(), companies: Iterable[str | None] = ()) -> dict:
    """Top bigrams under each association measure (for the evaluation), with the
    same exclusions as :func:`skill_phrases` so the measures are compared fairly."""
    exclude = A.NON_SKILL_PHRASES | company_ngrams(companies, known)
    return {m: [" ".join(ng) for ng, _, _ in A.collocations(sentences, n=2, min_freq=min_freq, top=top,
                                                             measure=m, exclude=exclude)]
            for m in MEASURES}


def sentiment_summary(per_posting: list[dict], titles: list[str]) -> dict:
    """Overall VADER distribution, a histogram of compound scores, and mean by title."""
    n = len(per_posting)
    labels = FreqDist(s["label"] for s in per_posting)
    mean = round(sum(s["compound"] for s in per_posting) / n, 4) if n else 0.0
    edges = [-1.0, -0.5, -0.05, 0.05, 0.25, 0.5, 1.0]
    hist = []
    for lo, hi in zip(edges, edges[1:]):
        k = sum(1 for s in per_posting if lo <= s["compound"] < hi or (hi == 1.0 and s["compound"] == 1.0))
        hist.append({"from": lo, "to": hi, "n_postings": k})
    by_title: dict[str, list[float]] = {}
    for t, s in zip(titles, per_posting):
        by_title.setdefault(t, []).append(s["compound"])
    return {
        "n_postings": n,
        "mean_compound": mean,
        "labels": [{"label": lab, "n_postings": labels[lab], "pct": pct(labels[lab], n)}
                   for lab in ("positive", "neutral", "negative")],
        "histogram": hist,
        "by_title": sorted(({"id": t, "mean_compound": round(sum(v) / len(v), 4), "n_postings": len(v)}
                            for t, v in by_title.items() if len(v) >= 10),
                           key=lambda r: (-r["mean_compound"], r["id"])),
        "method": "NLTK VADER polarity_scores per sentence, averaged per posting; label cut-offs ±0.05",
    }
