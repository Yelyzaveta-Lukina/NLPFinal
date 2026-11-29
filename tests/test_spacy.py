"""spaCy module (spacy-expert) regressions."""

from pathlib import Path

import pytest

import nlp_spacy as S

ROOT = Path(__file__).resolve().parents[1]
SKILL_WORDS = {p["pattern"] for p in S.read_patterns(ROOT / "patterns") if isinstance(p["pattern"], str)}


def ents(nlp, text):
    return {(e.text, e.label_) for e in nlp(text).ents}


def test_ruler_before_ner(nlp):
    names = nlp.pipe_names
    assert names.index("entity_ruler") < names.index("ner")


@pytest.mark.parametrize("text,skill", [
    ("3+ years of experience with Python and SQL is required.", "SQL"),
    ("3+ years of experience with Python and SQL is required.", "Python"),
    ("You will build dashboards in Tableau.", "Tableau"),
    ("Experience with AWS is a plus.", "AWS"),
])
def test_skills_are_skill_not_org_person_gpe(nlp, text, skill):
    assert (skill, "SKILL") in ents(nlp, text)


def test_symbol_skills_matched(nlp):
    doc = nlp("Sr Data Engineer needed: C++, C#, CI/CD.")
    found = {(e.text, e.ent_id_) for e in doc.ents if e.label_ == "SKILL"}
    assert {("C++", "cpp"), ("C#", "csharp"), ("CI/CD", "ci-cd")} <= found


def test_org_and_merged_gpe(nlp):
    r = S.extract(nlp("Microsoft is hiring a Data Analyst in Seattle, WA."), SKILL_WORDS)
    assert r["orgs"] == ["Microsoft"]
    assert r["locations"] == ["Seattle, WA"]
    assert [t["id"] for t in r["titles"]] == ["data-analyst"]


def test_gpe_pair_merged_and_normalized(nlp):
    r = S.extract(nlp("Join us in McLean, Virginia or anywhere in the United States."), SKILL_WORDS)
    assert "McLean, VA" in r["locations"] and "United States" in r["locations"]


def test_noun_chunks_keep_data_not_datum(nlp):
    r = S.extract(nlp("You will turn raw data into insight and manage cloud data platforms."), SKILL_WORDS)
    assert any("data" in p.split() for p in r["noun_phrases"])
    assert not any("datum" in p for p in r["noun_phrases"])


@pytest.mark.parametrize("text,level", [
    ("Knowledge of Docker preferred.", "preferred"),
    ("Experience with AWS is a plus.", "preferred"),
    ("3+ years of experience with Python is required.", "required"),
    ("You will use Tableau daily.", "unspecified"),
])
def test_required_vs_preferred(nlp, text, level):
    r = S.extract(nlp(text), SKILL_WORDS)
    assert r["skills"][0]["level"] == level


def test_degree_words_not_companies(nlp):
    r = S.extract(nlp("Bachelor's degree in Computer Science required."), SKILL_WORDS)
    assert "Bachelor" not in r["orgs"]


def test_displacy_render_escapes_html(nlp):
    html = S.render_example(nlp("Python <script>alert(1)</script> is required."), "t")
    assert "<script>" not in html
