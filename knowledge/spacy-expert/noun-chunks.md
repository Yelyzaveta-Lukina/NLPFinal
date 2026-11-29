# Noun chunks — candidate skill phrases

Sources: https://spacy.io/usage/linguistic-features#noun-chunks ,
https://spacy.io/api/span , https://spacy.io/api/token

## From the docs

Noun chunks are "base noun phrases" — "flat phrases that have a noun as their
head … a noun plus the words describing the noun". Iterate `doc.noun_chunks`.
Each chunk is a `Span` with a `root`; check `root.dep_` and `root.head`.

```python
doc = nlp("Autonomous cars shift insurance liability toward manufacturers")
for chunk in doc.noun_chunks:
    print(chunk.text, chunk.root.text, chunk.root.dep_, chunk.root.head.text)
```

| Text | root.text | root.dep_ | root.head.text |
|---|---|---|---|
| Autonomous cars | cars | `nsubj` | shift |
| insurance liability | liability | `dobj` | shift |
| manufacturers | manufacturers | `pobj` | toward |

The **parser** powers `noun_chunks` (and sentence boundaries). If the parser is
disabled — `spacy.load("en_core_web_sm", disable=["parser"])` — there are no
noun chunks. `Span` also has `.noun_chunks` (chunks inside a sentence or entity)
and `.conjuncts` (tokens coordinated with the root).

## Verified on job-posting sentences

| Sentence | noun chunks (text / root / dep / head) |
|---|---|
| Microsoft is hiring a Data Analyst in Seattle, WA. | `Microsoft` nsubj hiring · `a Data Analyst` / Analyst / dobj / hiring · `Seattle` pobj in · `WA` appos Seattle |
| Strong knowledge of machine learning and data visualization tools. | `Strong knowledge` (ROOT) · **`machine learning and data visualization tools`** / tools / pobj / of |
| You will build dashboards in Tableau and manage stakeholder relationships. | `dashboards` dobj build · `Tableau` pobj in · **`stakeholder relationships`** / relationships / dobj / manage |
| 3+ years of experience with Python and SQL is required. | `3+ years` · `experience` · `Python` pobj with · `SQL` conj Python |

Lessons:
- Chunks include determiners and adjectives (`a Data Analyst`, `Strong knowledge`) → clean before counting.
- Coordinated modifiers can merge two skills into one chunk
  (`machine learning and data visualization tools`). Split on `cc`/`conj`
  tokens, or rely on the PhraseMatcher for known skills.
- Chunks are good at finding **unknown multi-word skills** (`stakeholder
  relationships`, `data visualization tools`) that aren't in our patterns yet.

## Recipe — chunk → candidate phrase

```python
GENERIC = {"experience", "knowledge", "ability", "skill", "year", "team", "role", "candidate"}
INTENSIFIERS = {"strong", "excellent", "solid", "good", "proven", "great"}

def candidates(chunk):
    if chunk.ents:                      # already an entity (ORG, GPE, SKILL...) -> skip
        return []
    # split coordinated chunks: "machine learning and data visualization tools"
    parts, cur = [], []
    for t in chunk:
        if t.dep_ == "cc":
            parts.append(cur); cur = []
        else:
            cur.append(t)
    parts.append(cur)
    out = []
    for toks in parts:
        toks = [t for t in toks if t.pos_ not in {"DET", "PRON", "NUM"}
                and not t.is_stop and not t.is_punct and t.lower_ not in INTENSIFIERS]
        # lemmatize only the last (head) word: modifiers keep their text,
        # because en_core_web_sm lemmatizes "data" -> "datum"
        words = [t.lower_ for t in toks[:-1]] + [toks[-1].lemma_.lower()] if toks else []
        phrase = " ".join(words)
        if phrase and phrase not in GENERIC and len(toks) <= 4:
            out.append(phrase)
    return out
```

Verified outputs (plain `en_core_web_sm`, no EntityRuler yet):

| Sentence | candidates |
|---|---|
| You will build dashboards in Tableau and manage stakeholder relationships. | `dashboard`, `stakeholder relationship` |
| Strong knowledge of machine learning and data visualization tools. | `machine learning`, `data visualization tool` ("Strong knowledge" dropped) |
| Microsoft is hiring a Data Analyst in Seattle, WA. | `wa` |

Two gotchas this exposed:
- **`data` lemmatizes to `datum`** in `en_core_web_sm` — hence lemmatizing only
  the head word.
- Skipping chunks that contain entities also skips chunks NER got **wrong**
  (`Tableau` → GPE, `Data` of "Data Analyst" → ORG). With the EntityRuler
  before `ner` these become SKILL / JOB_TITLE entities, which is what we want;
  `wa` shows why the location merge in `named-entities.md` is needed.

The head lemma makes "dashboards" and "dashboard" count together. Lemmas come from
the rule-based `lemmatizer` (docs example, https://spacy.io/usage/linguistic-features#lemmatization):

```python
lemmatizer = nlp.get_pipe("lemmatizer")
print(lemmatizer.mode)  # 'rule'
doc = nlp("I was reading the paper.")
print([token.lemma_ for token in doc])
# ['I', 'be', 'read', 'the', 'paper', '.']
```
 Count candidates
across postings (document frequency), cross-check with NLTK collocations, and
send the top ones to `taxonomy-curator`. Chunks that overlap an existing
SKILL entity are already covered — skip them (`chunk.ents`).
