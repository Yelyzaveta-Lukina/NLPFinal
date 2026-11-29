# Matcher, PhraseMatcher, DependencyMatcher

Source: https://spacy.io/usage/rule-based-matching

## Matcher token attributes

`ORTH` (exact text), `LOWER`, `LEMMA`, `POS`, `IN` (value in list), `OP`.
Quantifiers: `!` (0 times), `?` (0 or 1), `+` (1+), `*` (0+).

## PhraseMatcher (large term lists)

```python
from spacy.lang.en import English
from spacy.matcher import PhraseMatcher

nlp = English()
matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
patterns = [nlp.make_doc(name) for name in ["Angela Merkel", "Barack Obama"]]
matcher.add("Names", patterns)

doc = nlp("angela merkel and us president barack Obama")
for match_id, start, end in matcher(doc):
    print("Matched based on lowercase token text:", doc[start:end])
```

Speed: build patterns with `nlp.make_doc(text)`, not `nlp(text)` — it only
tokenizes. (Exception: `attr="LEMMA"` needs the full pipeline for patterns.)

## DependencyMatcher

Needs a parser. First dict defines the anchor (`RIGHT_ID`, `RIGHT_ATTRS`);
later dicts add `LEFT_ID`, `REL_OP`, `RIGHT_ID`, `RIGHT_ATTRS` (Semgrex-style
operators like `>` = direct child).

```python
from spacy.matcher import DependencyMatcher
matcher = DependencyMatcher(nlp.vocab)
pattern = [{"RIGHT_ID": "anchor_founded", "RIGHT_ATTRS": {"ORTH": "founded"}}]
matcher.add("FOUNDED", [pattern])
doc = nlp("Smith founded two companies.")
print(matcher(doc))  # [(4851363122962674176, [1])]
```

## Combining models and rules — ruler placement

- **Before `ner`**: the entity recognizer respects the ruler's spans and adjusts
  its predictions around them — "can significantly improve accuracy". ← we do this.
- **After `ner`**: the ruler only adds spans that don't overlap model
  predictions, unless `overwrite_ents=True`.

## Overlaps

`from spacy.util import filter_spans` keeps the longest non-overlapping spans
(applied automatically for `doc.ents`; apply it yourself to PhraseMatcher output).
