# Named entities — companies and locations in job postings

Sources: https://spacy.io/usage/linguistic-features#named-entities ,
https://spacy.io/api/span , https://spacy.io/api/token , https://spacy.io/models/en

## What NER is (from the docs)

spaCy's entity recognizer is "an extremely fast statistical entity recognition
system that assigns labels to contiguous spans of tokens". Because models "are
statistical and strongly depend on the examples they were trained on, this
doesn't always work *perfectly* and might need some tuning later, depending
on your use case." `en_core_web_sm` was trained on OntoNotes 5 (news-style
text) and reports NER F 0.84 there — job ads are out of domain.

| Label | Docs description | Our use |
|---|---|---|
| `ORG` | Companies, agencies, institutions | **companies** |
| `GPE` | Geopolitical entity, i.e. countries, cities, states | **locations** |
| `LOC` | Non-GPE locations | locations (rare in ads) |
| `DATE`, `MONEY` | dates, money | ignore ("3+ years" is tagged `DATE`) |

`spacy.explain("GPE")` → `'Countries, cities, states'` (verified locally).

## Reading entities

Document level: `doc.ents` → `Span`s. Token level: `token.ent_iob_`
(`B` begins, `I` inside, `O` outside, `""` no tag set) and `token.ent_type_`.

```python
nlp = spacy.load("en_core_web_sm")
doc = nlp("San Francisco considers banning sidewalk delivery robots")
ents = [(e.text, e.start_char, e.end_char, e.label_) for e in doc.ents]
ent_san = [doc[0].text, doc[0].ent_iob_, doc[0].ent_type_]        # ['San', 'B', 'GPE']
ent_francisco = [doc[1].text, doc[1].ent_iob_, doc[1].ent_type_]  # ['Francisco', 'I', 'GPE']
```

Useful `Span` attributes (https://spacy.io/api/span): `text`, `start`/`end`
(token offsets), `start_char`/`end_char` (character offsets — export these for
UI highlights), `label_`, `ent_id_` (the EntityRuler pattern `id`), `root`, `sent`.

## Setting / fixing entities

Set entities at document level so token annotations stay consistent:

```python
from spacy.tokens import Span
doc = nlp("fb is hiring a new vice president of global policy")
fb_ent = Span(doc, 0, 1, label="ORG")
orig_ents = list(doc.ents)
doc.set_ents([fb_ent], default="unmodified")   # option 1: change only these spans
doc.ents = orig_ents + [fb_ent]                # option 2: assign the full list
```

## Verified on job-posting sentences (spaCy 3.8.18, en_core_web_sm 3.8.0)

| Sentence | `doc.ents` |
|---|---|
| Microsoft is hiring a Data Analyst in Seattle, WA. | `Microsoft` ORG, **`Data` ORG** ✗, `Seattle` GPE (`WA` not tagged) |
| Join Capital One in McLean, Virginia or work remotely … in the United States. | **`Capital One` missed** ✗, `McLean` GPE, `Virginia` GPE, `the United States` GPE |
| 3+ years of experience with Python and SQL is required. | `3+ years` DATE, **`Python` PERSON** ✗, **`SQL` ORG** ✗ |
| Experience with AWS is a plus. | **`AWS` ORG** ✗ |
| You will build dashboards in Tableau … | **`Tableau` GPE** ✗ |

## Rules for our pipeline

1. **EntityRuler before `ner`** with SKILL and JOB_TITLE patterns: the ruler
   claims `Python`, `SQL`, `AWS`, `Tableau`, `Data Analyst` first, so NER can't
   mislabel them (see `entityruler.md`, `matchers.md`).
2. Companies = `ORG` spans **minus** anything whose text matches a skill id;
   normalize ("Google LLC" → "google"). Prefer the dataset's `company_name`
   column for the Companies chart and use NER for evaluation and for companies
   *mentioned* in text.
3. Locations = `GPE`/`LOC`; merge "City, ST" pairs. spaCy parses `WA` as an
   `appos` of `Seattle` without tagging it, so join `GPE` + following
   `appos` token(s) via the dependency parse.
4. Strip a leading "the" for display ("the United States" → "United States").
5. Measure, don't assume: `eval-analyst` scores ORG/GPE against the gold set
   with `Scorer.score_spans(examples, "ents")`.
