# pandas I/O for the sample

Source: https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html (pandas 3.1 docs)

| Parameter | Default | Use |
|---|---|---|
| `usecols` | `None` | list **or callable** to keep only needed columns (saves memory on 517 MB) |
| `dtype` | `None` | e.g. `{"job_id": "int64", "title": "string"}` |
| `nrows` | `None` | quick experiments |
| `chunksize` | `None` | iterate in chunks if memory is tight |
| `compression` | `'infer'` | `.gz` read/written transparently |
| `encoding` | `None` (utf-8) | |
| `on_bad_lines` | `'error'` | `'warn'` / `'skip'` for malformed rows |
| `low_memory` | `True` | internal chunked parsing |
| `engine` | `None` | `'c'`, `'python'`, `'pyarrow'` |

```python
import pandas as pd
df = pd.read_csv("data/raw/postings.csv", usecols=lambda c: c in KEEP)
df = df.dropna(subset=["description", "title"])
df = df[df["description"].str.len().between(300, 15000)]
df = df.drop_duplicates(subset=["title", "description"])
sample = df.sample(n=3000, random_state=42)
sample.to_csv("data/postings_sample.csv.gz", index=False)  # gzip inferred from .gz
```

`DataFrame.sample(n=..., random_state=...)` makes the sample reproducible;
record the seed in `data/README.md`.
