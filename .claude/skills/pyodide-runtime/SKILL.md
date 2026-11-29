---
name: pyodide-runtime
description: "Running NLTK in the browser with Pyodide 314.0.8: module Web Worker, loadPackage('nltk'), unpackArchive of nltk_data.zip, JSON results, load-time budget, and the hard limit that spaCy cannot run in Pyodide. Use for the 'analyze your own posting' feature."
user-invocable: false
metadata:
  roster-id: S8
  owner: pyodide-engineer
---

# Pyodide runtime (S8)

**Owner:** `pyodide-engineer` · **Used by:** `nltk-expert`, `pyodide-engineer`, `frontend-engineer`, `test-engineer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Load from `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs` (pin the version).
- Run in a **module worker**: `new Worker("./webworker.mjs", { type: "module" })`. Classic `importScripts` workers are not supported.
- Init once: `loadPyodide()` → `loadPackage("nltk")` (built-in, NLTK 3.9.4) → fetch `nltk_data.zip` → `pyodide.unpackArchive(buf, "zip", {extractDir: "/home/pyodide/nltk_data"})` → load `analyzer.py` and `patterns/*.jsonl` → post `{ready: true}`.
- Never call `nltk.download()` or `micropip` for NLTK. spaCy and its deps are not available — don't try.
- Message protocol: `{id, text}` in; `{id, result}` or `{id, error}` out; result is a JSON string matching the analyzer contract.
- Cap input (~20k chars); no data leaves the browser.
- References: `knowledge/pyodide-engineer/`.
