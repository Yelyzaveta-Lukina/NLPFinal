# 03 — What spaCy does best in the Job Posting Skills Finder

> Role in the app: **understanding each posting.** spaCy owns named entities
> (companies, locations), rule-based recognition of job titles and skills
> (EntityRuler / PhraseMatcher), lemmas, noun chunks and dependency parsing.

Verified locally on **spaCy 3.8.18 + `en_core_web_sm` 3.8.0 / Python 3.13**
(Nov 2026). Model wheel is ~15 MB installed.

---

## 1. Install (works on Netlify's build image)

`en_core_web_sm` is **not on PyPI** (`pip install en_core_web_sm` fails). Pin the
GitHub release wheel directly in `requirements.txt` so Netlify's automatic
`pip install -r requirements.txt` gets it — no `python -m spacy download` step:

```text
spacy==3.8.18
nltk==3.9.4
pandas==3.0.*
jsonschema==4.26.*
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```

This is the repo's actual `requirements.txt` (single source of truth), verified
to install in ~20 s and run on Python 3.12.

Model choice:

| Model | Size | Notes |
|---|---|---|
| `en_core_web_sm` | ~15 MB | **recommended** — fast, good enough NER for ORG/GPE |
| `en_core_web_md` | ~40 MB | adds word vectors (similarity between skills) |
| `en_core_web_lg` | ~400 MB+ | better vectors; slow builds |
| `en_core_web_trf` | transformer | best NER, needs torch — too heavy for a Netlify build |

Measured throughput with `nlp.pipe(batch_size=64)`: **~37 postings/s** (~340
words each) on 4 CPUs → 5,000 postings ≈ 2–3 minutes. Disable unused components
to go faster: `nlp.pipe(texts, disable=["lemmatizer"])` when lemmas aren't
needed, or `n_process=2`.

## 2. Named entities — companies and locations

`en_core_web_sm` labels: `ORG` (companies), `GPE` (cities/states/countries),
`LOC` (non-GPE places), plus `PERSON`, `MONEY`, `DATE`, etc.

```python
import spacy
nlp = spacy.load("en_core_web_sm")
doc = nlp("Acme Analytics is hiring a Senior Data Scientist in Austin, Texas.")
[(e.text, e.label_) for e in doc.ents]
# [('Acme Analytics','ORG'), ('Austin','GPE'), ('Texas','GPE')]
```

**Real failure modes observed in testing (put these in the report):**

| Text | Statistical NER said | Should be |
|---|---|---|
| SQL | ORG | SKILL |
| AWS | ORG | SKILL (or ORG — ambiguous) |
| Kubernetes | ORG | SKILL |
| Java | PERSON | SKILL |
| Docker | PERSON | SKILL |

This is exactly why the app needs an **EntityRuler placed before `ner`**: rule
matches claim those spans first, and the statistical model can't overwrite them.

Aggregation tips:
- Companies: count `ORG` across postings, but subtract the skill list, and
  normalise (`"Google LLC"`, `"Google"` → `google`). The dataset's own
  `company_name` column is ground truth — use it to **evaluate** NER precision/recall.
- Locations: join adjacent GPEs ("Austin, Texas") into one location; compare to
  the dataset's `location` column.
- Many postings never name the hiring company in the description ("We are…") —
  report NER coverage honestly.

## 3. EntityRuler — job titles and skills as entities

```python
ruler = nlp.add_pipe("entity_ruler", before="ner",
                     config={"phrase_matcher_attr": "LOWER",   # case-insensitive
                             "overwrite_ents": True})
ruler.add_patterns([
    {"label": "JOB_TITLE", "pattern": "senior data scientist"},
    {"label": "JOB_TITLE", "pattern": "software engineer"},
    {"label": "SKILL", "pattern": "machine learning", "id": "machine-learning"},
    {"label": "SKILL", "pattern": "python", "id": "python"},
    # token patterns for symbol-heavy skills. Verified tokenization in en_core_web_sm:
    # "C++" -> ['C++'] (1 token), ".NET" / "Node.js" -> 1 token,
    # "C#" -> ['C', '#'], "CI/CD" -> ['CI', '/', 'CD']
    {"label": "SKILL", "pattern": [{"LOWER": "c++"}], "id": "cpp"},
    {"label": "SKILL", "pattern": [{"LOWER": "c"}, {"ORTH": "#"}], "id": "csharp"},
    {"label": "SKILL", "pattern": [{"LOWER": "ci"}, {"ORTH": "/"}, {"LOWER": "cd"}], "id": "ci-cd"},
    # flexible title: (senior|junior|lead)? data (analyst|engineer|scientist)
    {"label": "JOB_TITLE", "pattern": [
        {"LOWER": {"IN": ["senior", "sr", "junior", "jr", "lead", "principal"]}, "OP": "?"},
        {"LOWER": "data"},
        {"LOWER": {"IN": ["analyst", "engineer", "scientist"]}}]},
])
```

- String patterns → compiled into a `PhraseMatcher` (fast, thousands of terms).
- Token patterns (lists of dicts) → `Matcher` (flexible: optional words, `IN`,
  `LEMMA`, `POS`).
- The `"id"` field gives a canonical skill id (`ent.ent_id_`), so "ML",
  "machine learning", "Machine-Learning" all count as one skill.
- Save/load patterns as JSONL: `ruler.to_disk("patterns.jsonl")` /
  `ruler.from_disk(...)`. **The same JSONL file can be shipped to the browser**
  as the gazetteer for the live analyzer (see 05).

Verified output with the ruler before `ner`:
`('Senior Data Scientist','JOB_TITLE'), ('Python','SKILL'), ('machine learning','SKILL')`.

## 4. PhraseMatcher — large skill vocabularies

When skills should be *matches*, not entities (e.g. so they don't fight with
ORG/GPE), use the matcher directly:

```python
from spacy.matcher import PhraseMatcher
pm = PhraseMatcher(nlp.vocab, attr="LOWER")
pm.add("SKILL", [nlp.make_doc(s) for s in skill_list])   # use make_doc: fast
skills = {doc[s:e].text.lower() for _, s, e in pm(doc)}
```

Verified: found `['SQL', 'project management', 'AWS']` and
`['Docker', 'Kubernetes', 'project management']` in the test postings.
Use `attr="LEMMA"` if plural forms matter ("databases" → "database"), but then
patterns must be created with `nlp(...)` (needs the lemmatizer) instead of `make_doc`.

Filter overlapping matches with `spacy.util.filter_spans` (keeps the longest —
"machine learning engineer" beats "machine learning").

## 5. Lemmas

`token.lemma_` normalises "managing/managed/manages" → "manage",
"databases" → "database". Use spaCy lemmas (not NLTK stemmers) to build the
counting vocabulary, then pass the lemmas to NLTK `FreqDist` — another natural
NLTK+spaCy hand-off.

## 6. Noun chunks — discovering unknown skills

`doc.noun_chunks` yields base noun phrases (needs the parser):
`['Acme Analytics', 'a Senior Data Scientist', 'Austin', 'Texas', 'you', 'Python']`.

Strip determiners/pronouns, lemmatise, count across the corpus → candidate
skills not in the vocabulary ("data pipelines", "stakeholder management").
Combine with NLTK collocations; anything that ranks high in both is a strong
candidate.

```python
def clean_chunk(chunk):
    toks = [t for t in chunk if t.pos_ not in {"DET", "PRON"} and not t.is_stop]
    if not toks:
        return ""
    # lemmatize only the head word: en_core_web_sm turns "data" into "datum"
    return " ".join([t.lower_ for t in toks[:-1]] + [toks[-1].lemma_.lower()])
```

Also split coordinated chunks on `cc` tokens ("machine learning and data
visualization tools" is one chunk). The full, verified recipe is in
`knowledge/spacy-expert/noun-chunks.md`.

## 7. Dependency parsing — requirement context

The parse tells *how* a skill is mentioned. Useful patterns:

| Pattern | Example | Meaning |
|---|---|---|
| skill is `dobj`/`pobj` of *use/know/experience with* | "use **Python**" | required tool |
| `amod` adjective on skill | "**strong** Python", "**excellent** communication" | emphasis |
| skill under head "plus/preferred/nice" | "AWS **is a plus**" | nice-to-have vs required |
| `nummod` + "years" | "**5** years of SQL" | experience level |

```python
for tok in doc:
    if tok.dep_ == "dobj":
        print(tok.text, "<-", tok.head.lemma_)
# Python <- use, models <- build, Scientist <- hire
```

spaCy's `DependencyMatcher` can express these as patterns. A realistic scope
for the project: classify each skill mention as **required vs preferred** by
looking for "preferred / plus / nice to have / bonus" in the same sentence or
on the head chain — and show the split in the UI. Note `en_core_web_sm`'s parser
makes errors on long, list-heavy sentences (we saw "pipelines" attached to
"learning"), so keep rules simple.

## 8. Custom attributes and pipeline component (clean code)

```python
from spacy.language import Language
from spacy.tokens import Doc
Doc.set_extension("skills", default=[])

@Language.component("collect_skills")
def collect_skills(doc):
    doc._.skills = sorted({e.ent_id_ or e.text.lower() for e in doc.ents if e.label_ == "SKILL"})
    return doc

nlp.add_pipe("collect_skills", last=True)
```

## 9. What spaCy can NOT do here

- **Cannot run in the browser via Pyodide** (not a Pyodide package; compiled
  deps `blis`, `thinc`, `cymem`, `preshed`, `murmurhash`, `srsly` are not built
  for WebAssembly). Details in [05-netlify-architecture.md](05-netlify-architecture.md).
- Cannot run in Netlify Functions (no Python runtime there).
- ⇒ spaCy runs **at build time** (Netlify build or GitHub Actions) on the
  dataset, and its outputs (JSON stats + pattern JSONL) are what ship to users.

## Sources

- Rule-based matching (Matcher, PhraseMatcher, EntityRuler, DependencyMatcher): https://spacy.io/usage/rule-based-matching
- EntityRuler API: https://spacy.io/api/entityruler
- Linguistic features (NER, noun chunks, lemmas, dependencies): https://spacy.io/usage/linguistic-features
- Models: https://spacy.io/models/en and https://github.com/explosion/spacy-models/releases
- Processing pipelines / `nlp.pipe`: https://spacy.io/usage/processing-pipelines
