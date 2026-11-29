# Validating with jsonschema

Source: https://python-jsonschema.readthedocs.io/en/stable/validate/ (jsonschema 4.26)

```python
>>> validate([2, 3, 4], {"maxItems": 2})
ValidationError: [2, 3, 4] is too long

Draft202012Validator.check_schema(schema)        # schema itself valid? raises SchemaError

>>> v = Draft202012Validator(schema)
>>> for error in sorted(v.iter_errors([2, 3, 4]), key=str):
...     print(error.message)
```

Use `jsonschema.validate(instance, schema)` for one-offs; for many files reuse
one `Draft202012Validator(schema)` and `iter_errors` to report **all** problems.

Verified locally:
`iter_errors({"skills": 3})` on a schema requiring `schema_version` and an array
`skills` → `["'schema_version' is a required property", "3 is not of type 'array'"]`.

Schemas live in `schemas/*.schema.json`; the same files are used by `test-engineer`.
