---
name: nlp-evaluation
description: "How we measure quality: 100-posting hand-labelled reference set with char offsets, micro precision/recall/F for SKILL and JOB_TITLE, spaCy Scorer for ORG/GPE, ruler-before-vs-after-ner ablation, collocation measure comparison, and error analysis routed to owners. Use when judging any extraction quality claim."
user-invocable: false
metadata:
  roster-id: S11
  owner: eval-analyst
---

# NLP evaluation (S11)

**Owner:** `eval-analyst` · **Used by:** `nltk-expert`, `spacy-expert`, `taxonomy-curator`, `eval-analyst`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Gold set: `eval/gold.jsonl`, 100 postings (seed 7), labels SKILL, JOB_TITLE, ORG, GPE as `(start, end, label)`.
- Metrics: precision = tp/(tp+fp), recall = tp/(tp+fn), F1; report **micro** overall + per label/per skill.
- spaCy: `Scorer.score_spans(examples, "ents")` → `ents_p`, `ents_r`, `ents_f`, `ents_per_type`.
- Ablations: EntityRuler before vs after `ner`; with vs without boilerplate filter.
- Collocations: precision@20 judged by hand for likelihood_ratio, pmi (freq ≥ 5), chi_sq, raw_freq.
- Report numbers only from code output (`site/data/eval.json`); state that job ads are out of domain for en_core_web_sm (model card NER F 0.84 on OntoNotes).
- Route errors: false-positive skills → taxonomy-curator; NER confusions → spacy-expert; boilerplate phrases → nltk-expert.
- References: `knowledge/eval-analyst/`.
