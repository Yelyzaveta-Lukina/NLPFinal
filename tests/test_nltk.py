"""NLTK module + browser analyzer under CPython with nltk 3.9.4 and the vendored nltk_data/.

Same NLTK version as Pyodide 314.0.8 ships, so this is the closest CPython check
of the code that runs in the browser.
"""

import json
from importlib.metadata import version
from pathlib import Path

import nltk
import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def test_nltk_version_matches_pyodide():
    assert version("nltk") == "3.9.4"


def test_only_vendored_data_is_used(nltk_ready):
    assert nltk.data.path == [str(ROOT / "nltk_data")]
    from nltk.corpus import stopwords

    assert len(stopwords.words("english")) == 198
    assert str(stopwords.root).startswith(str(ROOT / "nltk_data" / "corpora" / "stopwords.zip"))
    assert str(ROOT / "nltk_data" / "tokenizers" / "punkt_tab.zip") in str(nltk.data.find("tokenizers/punkt_tab/english/"))


def test_tokenizer_keeps_symbol_skills(nltk_ready):
    toks = nltk.word_tokenize("Experience with C++, C#, .NET, Node.js and CI/CD.")
    assert "C++" in toks and "CI/CD" in toks and ".NET" in toks and "Node.js" in toks


def test_stopwords_plus_boilerplate(nltk_ready):
    A = nltk_ready
    stop = A.stop_words()
    assert {"the", "and", "experience", "team", "role"} <= stop
    assert not {"python", "management", "data", "learning", "time"} & stop


def test_collocations_sentence_recipe_has_no_fake_pairs(nltk_ready):
    A = nltk_ready
    postings = ["Machine learning and project management. Python required.",
                "Python required. Machine learning and project management.",
                "We need machine learning and project management. Python required."]
    sents = [s for p in postings for s in A.sentence_tokens(p)]
    pairs = {ng for ng, _, _ in A.collocations(sents, min_freq=2)}
    assert ("machine", "learning") in pairs and ("project", "management") in pairs
    assert ("learning", "project") not in pairs      # stopword gap
    assert ("required", "python") not in pairs       # across sentences / postings
    single_stream = A.collocations([[t for s in sents for t in s]], min_freq=1)
    assert ("management", "python") in {ng for ng, _, _ in single_stream}  # cross-sentence pair the recipe avoids


def test_vader_scores(nltk_ready):
    A = nltk_ready
    good = A.sentiment(["Great benefits and a supportive team!"])
    assert good["label"] == "positive" and good["compound"] == pytest.approx(0.8478, abs=1e-4)
    bad = A.sentiment(["This job is stressful, repetitive and physically demanding."])
    assert bad["label"] == "negative" and bad["compound"] < -0.5


def test_boilerplate_sentences_skipped(nltk_ready):
    A = nltk_ready
    sents = A.sentence_texts("Build SQL reports.\nAcme is an equal opportunity employer.")
    assert sents == ["Build SQL reports."]


@pytest.fixture(scope="module")
def matcher(nltk_ready):
    return nltk_ready.PhraseMatcher.from_jsonl(*((ROOT / "patterns" / f).read_text(encoding="utf-8")
                                                 for f in ("skills.jsonl", "job_titles.jsonl")))


def test_analyzer_result_matches_contract(nltk_ready, matcher):
    text = ("We are hiring a Senior Data Analyst. You need machine learning and project management. "
            "Machine learning and project management matter. Experience with C#, CI/CD and SQL is required!")
    result = json.loads(nltk_ready.analyze(text, matcher))
    schema = json.loads((ROOT / "schemas" / "analyzer_result.schema.json").read_text(encoding="utf-8"))
    assert not list(Draft202012Validator(schema).iter_errors(result))
    found = {result["text"][s["start"]:s["end"]] for s in result["skills"]}
    assert {"machine learning", "C#", "CI/CD", "SQL"} <= found
    assert [result["text"][t["start"]:t["end"]] for t in result["titles"]] == ["Data Analyst"]
    assert {"a": "machine", "b": "learning", "n": 2} in result["bigrams"]
    assert {"a": "learning", "b": "project", "n": 2} not in result["bigrams"]


def test_analyzer_caps_input(nltk_ready, matcher):
    result = json.loads(nltk_ready.analyze("Python. " * 5000, matcher))
    assert result["truncated"] is True and len(result["text"]) <= 20000


def test_matcher_word_boundaries(matcher):
    ids = [m["id"] for m in matcher.find("HTML and Power BI; learn quickly")]
    assert ids == ["html", "power-bi"]  # no "ml" inside "html", no "rn" inside "learn"
