---
name: spacy-pipeline
description: "How this project uses spaCy 3.8 + en_core_web_sm: install from wheel URL, nlp.pipe batching, EntityRuler (SKILL, JOB_TITLE) before ner, PhraseMatcher on LOWER, ORG/GPE entities, lemmas, noun chunks, dependency rules for required vs preferred, displaCy at build time. Use for any spaCy code or question."
user-invocable: false
metadata:
  roster-id: S3
  owner: spacy-expert
---

# spaCy pipeline (S3)

**Owner:** `spacy-expert` · **Used by:** `spacy-expert`, `taxonomy-curator`, `pipeline-engineer`, `eval-analyst`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Model: `en_core_web_sm` 3.8.0 (12 MB, MIT), installed from its GitHub wheel URL in `requirements.txt` (not on PyPI).
- Always `nlp.pipe(texts, batch_size=64, as_tuples=True)` for corpora (~37 postings/s measured).
- `entity_ruler` goes **before `ner`** with `{"phrase_matcher_attr": "LOWER", "overwrite_ents": True}`; patterns from `patterns/*.jsonl` (owned by taxonomy-curator). Before-ner placement lets NER respect rule spans.
- Known NER errors without rules: SQL/AWS/Kubernetes → ORG, Java/Docker → PERSON. Filter ORG entities against the skill list.
- Symbol skills need token patterns: `C#` → `C`,`#`; `CI/CD` → `CI`,`/`,`CD`; `C++` is one token.
- Companies = `ORG`, locations = `GPE` (+`LOC`); merge adjacent GPEs ("Austin, Texas").
- Noun chunks need the parser; lemmas need the lemmatizer — don't disable them in passes that use them.
- Use `spacy.util.filter_spans` on PhraseMatcher output; use `ent.ent_id_` for canonical skill ids.
- displaCy: only `displacy.render(...)` at build time (no `serve`).
- spaCy never runs in the browser or in Netlify Functions.
- References: `knowledge/spacy-expert/`, `docs/03-spacy.md`.
