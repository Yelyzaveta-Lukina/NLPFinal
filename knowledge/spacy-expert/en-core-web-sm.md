# en_core_web_sm

Source: https://spacy.io/models/en

| Fact | Value |
|---|---|
| Latest version | **3.8.0** (for spaCy 3.8.x) |
| Download size | **12 MB** (≈15 MB installed, measured) |
| Pipeline | `tok2vec`, `tagger`, `parser`, `senter`, `ner`, `attribute_ruler`, `lemmatizer` |
| NER labels | `CARDINAL`, `DATE`, `EVENT`, `FAC`, `GPE`, `LANGUAGE`, `LAW`, `LOC`, `MONEY`, `NORP`, `ORDINAL`, `ORG`, `PERCENT`, `PERSON`, `PRODUCT`, `QUANTITY`, `TIME`, `WORK_OF_ART` |
| Accuracy | NER F 0.84 (P 0.84 / R 0.84), TAG 0.97, UAS 0.92, LAS 0.90 |
| Training sources | OntoNotes 5, ClearNLP constituent-to-dependency conversion, WordNet 3.0 |
| License | MIT |

Other English pipelines: `en_core_web_md` 31 MB, `en_core_web_lg` 382 MB,
`en_core_web_trf` 436 MB. `sm` is the right choice for a Netlify build.

## Install (not on PyPI)

```text
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```

Put that line in `requirements.txt`; `pip install en_core_web_sm` fails.
`python -m spacy download en_core_web_sm` also works locally but adds a build step.

## Labels we use

`ORG` → companies, `GPE` (+ `LOC`) → locations. There is **no** SKILL or
JOB_TITLE label — those come from our EntityRuler. The 0.84 NER F-score is on
news-style OntoNotes; on job postings, expect lower and measure it (see eval).
Observed errors: `SQL`/`AWS`/`Kubernetes` → ORG, `Java`/`Docker` → PERSON.
