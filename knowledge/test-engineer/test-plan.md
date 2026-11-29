# Test plan (project)

| Layer | Tool | Checks |
|---|---|---|
| Patterns | pytest | JSONL parses, unique `id`s, lowercase phrases, every token pattern has a phrase alias |
| NLTK module | pytest | tokenizer keeps `C++`; stopword+boilerplate filter; collocations on fixture text return `('machine','learning')` and **never** the fake pairs `('learning','project')` (stopword gap) or `('required','python')` (cross-posting) |
| spaCy module | pytest (session `nlp`) | ruler before `ner`; `SQL`/`Python`/`Tableau` → SKILL not ORG/PERSON/GPE; `C#`, `CI/CD` matched; ORG/GPE on fixture posting; noun-chunk candidates keep `data` (not `datum`); "Knowledge of Docker preferred." → preferred |
| Build | pytest | `build.py` on 20 fixture postings writes every file; all validate against `schemas/`; no `NaN`; total size < 1 MB; no emails/phones in output |
| Browser | Playwright | dashboard renders 5 views; tables match JSON; analyzer reaches "ready", highlights `Python` in a pasted posting; works at 360 px |
| Deploy | Playwright on Deploy Preview | same smoke tests against the preview URL |

Never skip or weaken a failing test to get green — report it to the owner agent.
