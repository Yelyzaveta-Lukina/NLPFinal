# Evaluation plan (project)

1. **Reference set**: 100 postings from the sample (seed 7, disjoint from
   examples shown in the UI). Hand-label SKILL, JOB_TITLE, ORG (hiring
   company), GPE/location — as char offsets in `eval/gold.jsonl`.
2. **Report** (`site/data/eval.json` + report section):
   - spaCy NER ORG/GPE: P/R/F (Scorer) — and vs the dataset's own
     `company_name`/`location` columns as a second, weaker check.
   - SKILL and JOB_TITLE matching: micro P/R/F, top false positives/negatives.
   - Ablation: EntityRuler **before** vs **after** `ner` (expected: before wins).
   - Collocations: precision@20 of "is this a real skill phrase?" for
     `likelihood_ratio`, `pmi` (freq ≥ 5), `chi_sq`, `raw_freq`.
3. Error analysis drives fixes: send false positives to `taxonomy-curator`,
   NER confusions to `spacy-expert`, boilerplate phrases to `nltk-expert`.
4. Compare honestly with the model card (NER F 0.84 on OntoNotes) — job ads
   are out of domain.
