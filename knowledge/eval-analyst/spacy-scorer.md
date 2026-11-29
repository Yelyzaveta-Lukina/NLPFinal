# spaCy Scorer

Source: https://spacy.io/api/scorer

- `Scorer` works on `Example` objects (prediction + gold); `nlp.evaluate(examples)`
  creates one for you.
- `Scorer.score_spans(examples, attr, *, getter=getattr, has_annotation=None,
  labeled=True, allow_overlap=False)` → `{attr}_p`, `{attr}_r`, `{attr}_f`,
  `{attr}_per_type`. For entities: `ents_p`, `ents_r`, `ents_f`, `ents_per_type`.
- `labeled=False` → a span matches if start and end match, ignoring the label.

Verified locally (spaCy 3.8.18):

```python
from spacy.training import Example
from spacy.scorer import Scorer
pred = nlp("Google is hiring in Austin, Texas.")
ex = Example.from_dict(pred, {"entities": [(0,6,"ORG"), (20,26,"GPE"), (28,33,"GPE")]})
s = Scorer.score_spans([ex], "ents")
# {'ents_p': 1.0, 'ents_r': 1.0, 'ents_f': 1.0}, per type: ['GPE', 'ORG']
```

Gold entities are character offsets `(start, end, label)`.
