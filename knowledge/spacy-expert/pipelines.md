# Processing pipelines

Source: https://spacy.io/usage/processing-pipelines

## `nlp.pipe` — always use it for many texts

- `nlp.pipe(texts, batch_size=..., n_process=..., as_tuples=False, disable=[...])`
- `n_process=4` (or `-1` for all CPUs) enables multiprocessing.
- `batch_size` defaults to `nlp.batch_size`.
- `as_tuples=True`: input `(text, context)` → output `(doc, context)`. Use it to
  carry the posting's `job_id` alongside each Doc.

```python
for doc in nlp.pipe(texts, disable=["tagger", "parser", "lemmatizer"]):
    # Do something with the doc here
```

Measured locally: ~37 postings/s (~340 words each) with `batch_size=64` on 4 CPUs.

## Disable vs exclude

- **disable**: loaded but off; turn back on with `nlp.enable_pipe(name)`.
- **exclude**: not loaded at all.
- `spacy.load(name, disable=[...], exclude=[...], enable=[...])`
- Temporary: `with nlp.select_pipes(disable=["tagger", "parser", "lemmatizer"]): ...`

⚠️ `doc.noun_chunks` needs the **parser**, lemmas need the **lemmatizer** (which
uses tagger/attribute_ruler output). Don't disable them in the pass that needs them.

## Adding components

`nlp.add_pipe(name, before=..., after=..., first=False, last=True, config={...})`
— `before`/`after` take a component name or index. Our EntityRuler goes
`before="ner"`.

## Custom components

```python
from spacy.language import Language

@Language.component("info_component")
def my_component(doc):
    print(f"After tokenization, this doc has {len(doc)} tokens.")
    return doc

nlp.add_pipe("info_component", name="print_info", last=True)
```

## Extension attributes (`doc._.x`)

```python
Doc.set_extension("hello", default=True)                       # attribute
Doc.set_extension("hello", getter=get_hello_value, setter=set_hello_value)  # property
Doc.set_extension("hello", method=lambda doc, name: f"Hi {name}!")          # method
```

Project use: `Doc.set_extension("skills", default=[])` filled by a
`collect_skills` component placed last.
