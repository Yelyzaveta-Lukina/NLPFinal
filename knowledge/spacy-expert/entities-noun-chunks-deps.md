# Entities, noun chunks, lemmas, dependency parse

Source: https://spacy.io/usage/linguistic-features

## Lemmas

```python
nlp = spacy.load("en_core_web_sm")
lemmatizer = nlp.get_pipe("lemmatizer")
print(lemmatizer.mode)  # 'rule'
doc = nlp("I was reading the paper.")
print([token.lemma_ for token in doc])
# ['I', 'be', 'read', 'the', 'paper', '.']
```

## Noun chunks

Base noun phrases with a noun as head. Each chunk has `.root`, `root.dep_`,
`root.head`.

```python
doc = nlp("Autonomous cars shift insurance liability toward manufacturers")
for chunk in doc.noun_chunks:
    print(chunk.text, chunk.root.text, chunk.root.dep_, chunk.root.head.text)
```

## Dependency parse

Every token has one head: `token.head`, label `token.dep_`. Navigate with
`children`, `lefts`, `rights`, `n_lefts`, `n_rights`, `subtree`, `ancestors`,
`is_ancestor`.

```python
for token in doc:
    print(token.text, token.dep_, token.head.text, token.head.pos_,
          [child for child in token.children])
```

## Named entities

`doc.ents` → `Span`s with `text`, `start_char`, `end_char`, `label_`; token
level `token.ent_iob_`, `token.ent_type_`.

```python
doc = nlp("Apple is looking at buying U.K. startup for $1 billion")
for ent in doc.ents:
    print(ent.text, ent.start_char, ent.end_char, ent.label_)
```

## Setting entities manually

```python
from spacy.tokens import Span
doc = nlp("fb is hiring a new vice president of global policy")
fb_ent = Span(doc, 0, 1, label="ORG")
doc.set_ents([fb_ent], default="unmodified")
```

## Project patterns

- Use `start_char`/`end_char` to export highlight offsets for the UI.
- Required vs preferred: walk `token.ancestors`/sentence for "preferred",
  "plus", "nice to have", "bonus".
- Clean noun chunks: drop `DET`/`PRON` tokens and stopwords, then lemmatize
  (`"a Senior Data Scientist"` → `"senior data scientist"`).
