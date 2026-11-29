# Dependency parse — "experience with Python", required vs preferred

Sources: https://spacy.io/usage/linguistic-features#dependency-parse ,
https://spacy.io/api/token , https://spacy.io/usage/rule-based-matching#dependencymatcher

## From the docs

Every token has exactly one `head`; the arc label is `token.dep_`. Navigation
(Token API): `head`, `children`, `lefts`, `rights`, `n_lefts`, `n_rights`,
`subtree` (token + all descendants), `ancestors`, `is_ancestor()`,
`left_edge`/`right_edge` (edges of the subtree), `conjuncts` (coordinated
tokens, not including the token itself). `Doc.sents` yields sentence `Span`s
(the parser sets boundaries).

```python
from spacy.symbols import nsubj, VERB
doc = nlp("Autonomous cars shift insurance liability toward manufacturers")
verbs = set()
for possible_subject in doc:
    if possible_subject.dep == nsubj and possible_subject.head.pos == VERB:
        verbs.add(possible_subject.head)
```

`spacy.explain("pobj")` → `'object of preposition'`; `spacy.explain("conj")` → `'conjunct'`.

## Verified parses of job-posting phrases

```text
3+ years of experience with Python and SQL is required.
  experience --prep--> with --pobj--> Python --conj--> SQL
  years --nsubjpass--> required (ROOT)

Strong knowledge of machine learning and data visualization tools.
  knowledge --prep--> of --pobj--> tools
  tools <-compound- visualization <-compound- data ; learning --nmod--> tools

Experience with AWS is a plus.
  Experience --nsubj--> is (ROOT) ; plus --attr--> is ; with --pobj--> AWS
```

## Pattern 1 — "experience / knowledge / proficiency with|of|in X"

DependencyMatcher (verified; matches `experience with Python`,
`knowledge of tools`, `Experience with AWS`):

```python
from spacy.matcher import DependencyMatcher
m = DependencyMatcher(nlp.vocab)
m.add("EXP_WITH", [[
  {"RIGHT_ID": "exp",  "RIGHT_ATTRS": {"LEMMA": {"IN": ["experience", "knowledge", "proficiency"]}}},
  {"LEFT_ID": "exp",  "REL_OP": ">", "RIGHT_ID": "prep", "RIGHT_ATTRS": {"DEP": "prep", "LOWER": {"IN": ["with", "of", "in"]}}},
  {"LEFT_ID": "prep", "REL_OP": ">", "RIGHT_ID": "obj",  "RIGHT_ATTRS": {"DEP": "pobj"}},
]])
```

Then expand the object:
- **Coordination:** `obj.conjuncts` → `Python` gives `(SQL,)`, so both skills count.
- **Compounds:** the `pobj` is only the head noun (`tools`). Use
  `doc[obj.left_edge.i : obj.i + 1]` (or `obj.subtree`) to recover
  `machine learning and data visualization tools`, then let the PhraseMatcher
  find the known skills inside it.

## Pattern 2 — required vs preferred

Label every SKILL mention by its sentence context:

- **Preferred** if the sentence (`ent.sent`) contains *plus*, *preferred*,
  *nice to have*, *bonus*, *desirable*, or the skill's ancestors include
  `preferred`. Verified: in "Experience with AWS is a plus." the `nsubj`
  `Experience` (which governs `AWS`) and the `attr` `plus` share the head `is`.
- **Required** if the sentence contains *required*, *must*, *need*, or
  "N+ years" (`nummod` → `years`); otherwise **unspecified**.

```python
PREF = {"plus", "prefer", "preferred", "bonus", "desirable", "nice"}  # "preferred" lemmatizes to "prefer"
REQ  = {"require", "must", "need", "minimum"}

def requirement_level(ent):
    lemmas = {t.lemma_.lower() for t in ent.sent}
    if lemmas & PREF: return "preferred"
    if lemmas & REQ:  return "required"
    return "unspecified"
```

Verified: "…Python and SQL is required." → required; "Experience with AWS is a plus." →
preferred; "Knowledge of Docker preferred." → preferred (only after adding
`prefer` — the lemma of *preferred*); "You will use Excel daily." → unspecified.

Sentence-level keywords are more robust than deep tree rules:
`en_core_web_sm` (UAS 0.92 on OntoNotes) misparses long, list-heavy job-ad
sentences. Bullet lists often have no verb at all; split bullets into
separate lines before parsing so each becomes its own sentence.
