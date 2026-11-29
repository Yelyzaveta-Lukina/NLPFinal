# Writing JSON

Source: https://docs.python.org/3/library/json.html

- `ensure_ascii=True` (default) escapes non-ASCII; use `ensure_ascii=False`
  with `encoding="utf-8"` files for smaller, readable output.
- `indent=None` (default) → no newlines; `separators=(',', ':')` → most compact.
- `sort_keys=True` → stable diffs.
- `allow_nan=True` (default) writes `NaN`/`Infinity`, **which is not valid JSON
  for browsers' `JSON.parse`** → set `allow_nan=False` so bad numbers fail the build.

```python
>>> import json
>>> json.dumps([1, 2, 3, {'4': 5, '6': 7}], separators=(',', ':'))
'[1,2,3,{"4":5,"6":7}]'
```

Project helper:

```python
def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":"),
                               sort_keys=True, allow_nan=False), encoding="utf-8")
```
