# displaCy

Source: https://spacy.io/usage/visualizers

- `displacy.serve(...)` starts a local web server — **not usable on Netlify**.
- `displacy.render(...)` returns markup as a string — **use this at build time**.
- Styles: `"dep"` (dependency arcs), `"ent"` (entity highlights), `"span"`
  (overlapping spans, `spans_key` default `"sc"`).
- `ent` options: `ents` (labels to show; `None` = all), `colors` (label → color).
- `dep` options: `compact`, `color`, `bg`, `font`, `offset_x`.
- `page=True` wraps output as a full HTML page; Jupyter is auto-detected.

```python
from spacy import displacy
html = displacy.render([doc1, doc2], style="dep", page=True)
svg = displacy.render(doc, style="dep")
Path("/images/sentence.svg").open("w", encoding="utf-8").write(svg)
```

Manual mode (no Doc needed, `manual=True`):

```python
{
    "text": "But Google is starting from behind.",
    "ents": [{"start": 4, "end": 10, "label": "ORG"}],
    "title": None
}
```

## Project idea

At build time, render a few example postings with
`displacy.render(doc, style="ent", options={"ents": ["SKILL","JOB_TITLE","ORG","GPE"], "colors": {...}})`
and save the HTML fragments to `site/examples/*.html`. The dashboard can show
real spaCy highlighting with zero runtime Python. The browser analyzer can
reuse the same manual-mode JSON shape (`text` + `ents` with char offsets) to
draw its own highlights consistently.
