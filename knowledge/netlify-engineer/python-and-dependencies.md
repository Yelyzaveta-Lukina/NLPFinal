# Python at build time

Sources: https://docs.netlify.com/build/configure-builds/manage-dependencies/ ,
https://docs.netlify.com/build/configure-builds/available-software-at-build-time/

## Python version — one of

- `PYTHON_VERSION` environment variable (e.g. in `[build.environment]`)
- `runtime.txt` in the base directory: version **only**, `x.y`, **no trailing newline**
- `Pipfile` (Pipenv); `runtime.txt` wins over `Pipfile`

Build image table: Python default `3.x`; "any official Python version".

## Dependencies

- **pip**: commit `requirements.txt` in the base directory → Netlify runs
  `pip install` automatically before the build command.
- **Pipenv**: commit `Pipfile` (+ `Pipfile.lock`) → `pipenv install`.
- If both exist, `requirements.txt` wins and the `Pipfile` deps are ignored.
- Poetry/uv are not listed as auto-detected.

## Dependency cache

The first build installs everything; later builds reuse cached dependencies.
Changed requirements re-run the installer. If a build fails strangely, use
"Clear cache and deploy site". Cached paths: search `$NETLIFY_CACHE_DIR` in the
build image's `run-build-functions.sh`.

## Node

Default Node is 24 (`NODE_VERSION`, `.nvmrc`, `.node-version` override). Only
relevant if the frontend uses a bundler — our plan is plain static files.

## Project requirements.txt

The real file is `requirements.txt` at the repo root (single source of truth):

```text
spacy==3.8.18
nltk==3.9.4          # = Pyodide's built-in NLTK, so build and browser match
pandas==3.0.*
jsonschema==4.26.*
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```

Verified locally: `pip install -r requirements.txt` on **Python 3.12.3** took
~20 s; spaCy + EntityRuler + NLTK (from the vendored `nltk_data/`) +
jsonschema all ran. Direct wheel URLs work with plain `pip install -r`.
spaCy 3.8.18 ships Linux wheels for CPython 3.10–3.15 (`manylinux_2_28`; Ubuntu
24.04 qualifies) — https://pypi.org/project/spacy/3.8.18/#files .
