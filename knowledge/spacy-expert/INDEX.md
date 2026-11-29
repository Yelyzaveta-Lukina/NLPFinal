# Knowledge: spacy-expert

Read every file below before answering. Notes are taken from the official spaCy
documentation (spacy.io), fetched Nov 2026, plus checks we ran locally on spaCy
3.8.18 with `en_core_web_sm` 3.8.0. Project context lives in `docs/03-spacy.md`.

| File | Topic | Source |
|---|---|---|
| [pipelines.md](pipelines.md) | `nlp.pipe`, add/disable components, custom components, extensions | https://spacy.io/usage/processing-pipelines |
| [en-core-web-sm.md](en-core-web-sm.md) | the model: components, labels, accuracy, size, install | https://spacy.io/models/en |
| [named-entities.md](named-entities.md) | companies (ORG) and locations (GPE) as entities; observed errors on job ads | https://spacy.io/usage/linguistic-features#named-entities , https://spacy.io/api/span |
| [noun-chunks.md](noun-chunks.md) | skill phrases as noun chunks; cleaning recipe | https://spacy.io/usage/linguistic-features#noun-chunks |
| [dependency-parse.md](dependency-parse.md) | "experience with Python", conjuncts, required vs preferred | https://spacy.io/usage/linguistic-features#dependency-parse , https://spacy.io/api/token |
| [entityruler.md](entityruler.md) | EntityRuler config, pattern format, JSONL | https://spacy.io/api/entityruler |
| [matchers.md](matchers.md) | Matcher, PhraseMatcher, DependencyMatcher, ruler placement | https://spacy.io/usage/rule-based-matching |
| [displacy.md](displacy.md) | displaCy rendering to static HTML | https://spacy.io/usage/visualizers |
