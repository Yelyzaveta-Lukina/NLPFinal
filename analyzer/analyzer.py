"""NLTK text statistics shared by the build and the browser (Pyodide).

Owned by nltk-expert. Browser-safe: only the standard library and NLTK 3.9.4
(Pyodide's built-in version, ``loadPackage("nltk")``). No pandas, no spaCy, no
downloads -- NLTK data comes from the vendored ``nltk_data/`` folder, passed
to :func:`init`.

Used by ``pipeline/nlp_nltk.py`` at build time and by ``site/js/webworker.mjs``
in the browser, so both filter and count words the same way.

Recipes (``docs/02-nltk.md`` section 3, ``knowledge/nltk-expert/``):
- tokens: ``word_tokenize`` (needs ``punkt_tab``), lowercase, alphabetic only.
- stopwords: NLTK English list (198 words) + job-ad filler words (BOILERPLATE).
- collocations: one token list **per sentence** with stopwords kept,
  ``from_documents`` -> ``apply_freq_filter`` -> ``apply_word_filter`` (stopwords
  removed AFTER pairing) -> ``nbest(likelihood_ratio)``.
- sentiment: VADER ``polarity_scores`` per sentence, averaged per posting.
"""

from __future__ import annotations

import json
import re
from typing import Iterable

import nltk
from nltk import FreqDist
from nltk.collocations import (
    BigramAssocMeasures,
    BigramCollocationFinder,
    TrigramAssocMeasures,
    TrigramCollocationFinder,
)
from nltk.tokenize import sent_tokenize, word_tokenize

try:  # browser: text_cleaning.py sits next to this file
    from text_cleaning import clean
except ImportError:  # build/tests: pipeline/ is a package-less folder on sys.path
    from pipeline.text_cleaning import clean  # type: ignore[no-redef]

MAX_CHARS = 20_000

# Job-ad filler words removed from counts (on top of NLTK's English stopwords).
# Shared by build and browser. Keep words that are part of skill phrases
# ("management", "data", "time", "learning") OUT of this list.
BOILERPLATE = frozenset("""
experience experiences work working works team teams ability abilities strong skill skills job jobs
role roles position positions candidate candidates company companies including include includes
required require requires requirement requirements preferred prefer must will us opportunity
opportunities benefits benefit apply applicant applicants employer employers employment equal
qualified qualifications consideration regard without race color religion sex sexual orientation
gender identity national origin disability veteran status protected also within across well using
use used based related field degree bachelor bachelors master masters salary competitive insurance
paid looking join new plus etc year years knowledge understanding proficiency proficient familiarity
familiar exposure hands nice bonus excellent solid minimum professional practical equivalent good
great ideal successful responsibilities responsible duties including help helps make makes like
best able one two three four five day days every per may need needs want get offer offers provide
provides including excellent environment hire hiring time-off yes bring
""".split())

# Sentences that are legal/benefits boilerplate (EEO statements, benefits lists).
# They are skipped for word counts, collocations, sentiment and noun chunks,
# in the build and in the browser alike.
BOILERPLATE_SENTENCE_MARKERS = (
    "equal opportunity", "without regard to", "qualified applicants", "regardless of race",
    "reasonable accommodation", "e-verify", "benefits include", "we offer", "this position offers",
    "health insurance", "401(k)", "paid time off", "parental leave", "tuition reimbursement",
    # added after reviewing the real Kaggle sample (pay, ADA, legal and benefits sections)
    "essential functions", "essential duty", "physical demands", "pay range", "salary range", "base pay",
    "compensation range", "pay transparency", "total rewards", "federal, state", "genetic information",
    "affirmative action", "background check", "drug screen", "drug free", "drug-free", "medical, dental",
    "dental, vision", "life insurance", "disability insurance", "employee assistance", "stock purchase",
    "health savings", "employee resource group", "layoff", "please contact", "please visit", "please note",
    "additional information", "extended periods", "pounds", "diversity, equity", "other duties as assigned",
    "at-will", "accommodation", "this job description", "vision abilities", "close vision", "stoop", "kneel",
    "crouch", "lift and/or", "required to stand", "required to sit", "add, subtract", "fractions",
)

# Frequent job-ad phrases that are not skills (education requirements, places,
# generic wording). Dropped from collocation rankings, build and browser alike.
# Chosen by reviewing the real sample's top bigrams; see eval/phrase_judgments.json.
NON_SKILL_PHRASES = frozenset("""
high school|school diploma|united states|north america|track record|full time|part time|timely manner|
long term|wide range|subject matter|high level|fast paced|core values|currently seeking|proven track|
extended periods|real estate|computer science|health care|mental health|look forward|make sure|day day|
go above|third party|manage multiple|multiple projects|communicate effectively|positive attitude|
cover letter|general nature|industry trends
""".replace("\n", "").split("|"))

_STOP: frozenset[str] = frozenset()
_VADER = None


def init(nltk_data_dir: str | None = None) -> None:
    """Point NLTK at the vendored data and build the stopword set (call once)."""
    global _STOP
    if nltk_data_dir:
        # Only the vendored data: NLTK's find() prefers an unzipped package in ANY
        # path entry over our zips, so a stray ~/nltk_data would silently win.
        nltk.data.path[:] = [nltk_data_dir]
    from nltk.corpus import stopwords

    _STOP = frozenset(stopwords.words("english")) | BOILERPLATE


def stop_words() -> frozenset[str]:
    """NLTK English stopwords + BOILERPLATE (after :func:`init`)."""
    if not _STOP:
        init()
    return _STOP


def is_filtered(word: str) -> bool:
    """True for stopwords, filler words and 1-letter words."""
    return word in stop_words() or len(word) < 2


def is_boilerplate_sentence(sentence: str) -> bool:
    """True for EEO/legal and benefits sentences (see BOILERPLATE_SENTENCE_MARKERS)."""
    low = sentence.lower()
    return any(m in low for m in BOILERPLATE_SENTENCE_MARKERS)


def sentence_texts(text: str, drop_boilerplate: bool = True) -> list[str]:
    """Split cleaned text into sentences: one line = one bullet/paragraph, then
    ``sent_tokenize``. Boilerplate sentences are dropped unless asked otherwise."""
    out: list[str] = []
    for line in text.split("\n"):
        if line.strip():
            out.extend(s for s in sent_tokenize(line) if not (drop_boilerplate and is_boilerplate_sentence(s)))
    return out


def sentence_tokens(text: str) -> list[list[str]]:
    """One lowercase alphabetic token list per sentence, stopwords KEPT (gaps)."""
    return [[t.lower() for t in word_tokenize(s) if t.isalpha()] for s in sentence_texts(text)]


def content_words(sentences: Iterable[list[str]]) -> list[str]:
    """Tokens for FreqDist: stopwords and filler words removed."""
    return [t for s in sentences for t in s if not is_filtered(t)]


def _excluded(ngram: tuple[str, ...], exclude: frozenset[str] | set[str]) -> bool:
    """True if the n-gram, or any bigram inside it, is in ``exclude``."""
    if " ".join(ngram) in exclude:
        return True
    return any(" ".join(ngram[i:i + 2]) in exclude for i in range(len(ngram) - 1))


def collocations(sentences: list[list[str]], n: int = 2, min_freq: int = 5, top: int = 50,
                 measure: str = "likelihood_ratio", exclude: frozenset[str] | set[str] = NON_SKILL_PHRASES,
                 fixed_trigrams: bool = True) -> list[tuple[tuple[str, ...], float, int]]:
    """Top n-grams (n=2 or 3) by an association measure, per-sentence recipe.

    Returns ``[(ngram, score, freq)]``. Stopwords act as gaps: pairs are built
    first, then any n-gram containing a filtered word is dropped, then n-grams
    in ``exclude`` (``NON_SKILL_PHRASES`` by default). For trigrams,
    ``fixed_trigrams`` keeps only fixed expressions: the trigram must account
    for at least half of the occurrences of each bigram inside it, so
    "high school diploma" stays but "exceptional customer service" (an adjective
    + the "customer service" collocation) goes.
    """
    if n == 2:
        finder, measures = BigramCollocationFinder.from_documents(sentences), BigramAssocMeasures
    elif n == 3:
        finder, measures = TrigramCollocationFinder.from_documents(sentences), TrigramAssocMeasures
    else:
        raise ValueError("n must be 2 or 3")
    finder.apply_freq_filter(min_freq)
    finder.apply_word_filter(is_filtered)
    if exclude:
        finder.apply_ngram_filter(lambda *ng: _excluded(ng, exclude))
    if n == 3 and fixed_trigrams:
        pairs = BigramCollocationFinder.from_documents(sentences).ngram_fd
        keep = lambda ng: all(finder.ngram_fd[ng] >= 0.5 * pairs[ng[i:i + 2]] for i in (0, 1))
        finder.apply_ngram_filter(lambda *ng: not keep(ng))
    score_fn = getattr(measures, measure)
    scored = finder.score_ngrams(score_fn)[:top]
    return [(ng, float(score), int(finder.ngram_fd[ng])) for ng, score in scored]


def _vader():
    global _VADER
    if _VADER is None:
        stop_words()  # makes sure init() ran and nltk.data.path is set
        from nltk.sentiment.vader import SentimentIntensityAnalyzer

        _VADER = SentimentIntensityAnalyzer()
    return _VADER


def sentiment_label(compound: float) -> str:
    """VADER's usual cut-offs: >= 0.05 positive, <= -0.05 negative."""
    if compound >= 0.05:
        return "positive"
    if compound <= -0.05:
        return "negative"
    return "neutral"


def sentiment(sentences: list[str]) -> dict:
    """Mean VADER scores over sentences (VADER is tuned for short texts)."""
    sid = _vader()
    scores = [sid.polarity_scores(s) for s in sentences if s.strip()]
    if not scores:
        return {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0, "label": "neutral", "n_sentences": 0}
    mean = {k: round(sum(x[k] for x in scores) / len(scores), 4) for k in ("compound", "pos", "neu", "neg")}
    mean["label"] = sentiment_label(mean["compound"])
    mean["n_sentences"] = len(scores)
    return mean


class PhraseMatcher:
    """Case-insensitive phrase matcher over ``patterns/*.jsonl`` (browser stand-in
    for spaCy's EntityRuler). Uses phrase patterns only; token patterns are
    skipped. Longest match wins, matches don't overlap.
    """

    def __init__(self, patterns: Iterable[dict]):
        self.lookup: dict[str, tuple[str, str]] = {}
        for p in patterns:
            if isinstance(p.get("pattern"), str):
                self.lookup.setdefault(p["pattern"].lower(), (p["label"], p["id"]))
        alts = "|".join(re.escape(k) for k in sorted(self.lookup, key=len, reverse=True))
        self.regex = re.compile(rf"(?<![a-z0-9])(?:{alts})(?![a-z0-9])") if alts else None

    @classmethod
    def from_jsonl(cls, *texts: str) -> "PhraseMatcher":
        return cls(json.loads(line) for t in texts for line in t.splitlines() if line.strip())

    def find(self, text: str) -> list[dict]:
        """``[{label, id, start, end}]`` with character offsets into ``text``."""
        if self.regex is None:
            return []
        out = []
        for m in self.regex.finditer(text.lower()):
            label, pid = self.lookup[m.group(0)]
            out.append({"label": label, "id": pid, "start": m.start(), "end": m.end()})
        return out


def analyze(text: str, matcher: PhraseMatcher | None = None, top_words: int = 20,
            top_bigrams: int = 10) -> str:
    """Analyze one pasted posting; returns the analyzer-contract JSON string.

    ``{text, truncated, n_sentences, n_tokens, tokens_top:[{w,n}], bigrams:[{a,b,n}],
    skills:[{id,start,end}], titles:[{id,start,end}], sentiment:{...}}``.
    Offsets refer to ``text`` (the cleaned text that is returned too).
    """
    raw = text if isinstance(text, str) else ""
    truncated = len(raw) > MAX_CHARS
    cleaned = clean(raw[:MAX_CHARS])
    sents_text = sentence_texts(cleaned)
    sents = [[t.lower() for t in word_tokenize(s) if t.isalpha()] for s in sents_text]
    words = content_words(sents)
    # A single posting is a tiny corpus: min_freq 2 instead of the corpus's 5.
    pairs = collocations(sents, n=2, min_freq=2, top=top_bigrams)
    found = matcher.find(cleaned) if matcher else []
    return json.dumps({
        "text": cleaned,
        "truncated": truncated,
        "n_sentences": len(sents_text),
        "n_tokens": sum(len(s) for s in sents),
        "tokens_top": [{"w": w, "n": n} for w, n in FreqDist(words).most_common(top_words)],
        "bigrams": [{"a": a, "b": b, "n": f} for (a, b), _, f in pairs],
        "skills": [{"id": m["id"], "start": m["start"], "end": m["end"]} for m in found if m["label"] == "SKILL"],
        "titles": [{"id": m["id"], "start": m["start"], "end": m["end"]} for m in found if m["label"] == "JOB_TITLE"],
        "sentiment": sentiment(sents_text),
    }, ensure_ascii=False)
