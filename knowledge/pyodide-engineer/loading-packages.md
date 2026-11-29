# Loading packages

Source: https://pyodide.org/en/stable/usage/loading-packages.html

| | `pyodide.loadPackage()` (JS) | `micropip.install()` (Python) |
|---|---|---|
| What | packages built with Pyodide | pure-Python wheels from PyPI + Pyodide/emscripten wasm32 wheels |
| Dependency resolution | none for custom URLs | yes |
| Overhead | lower | needs the `micropip` package |

Docs advice: use `micropip.install()` for everything **except** loading
micropip itself, or when optimizing for size and you don't need PyPI installs.
→ **We only need NLTK, which is a built-in Pyodide package, so use
`await pyodide.loadPackage("nltk")` and skip micropip entirely.**

- `pyodide.loadPackagesFromImports(code)` downloads Pyodide-distribution
  packages a snippet imports (not PyPI).
- Custom wheel URLs:

```python
import micropip
micropip.install(
    'https://example.com/files/snowballstemmer-2.0.0-py2.py3-none-any.whl'
)
```
```javascript
await pyodide.loadPackage(
  "https://foo/bar/numpy-1.22.3-cp310-cp310-emscripten_3_1_13_wasm32.whl",
);
```

Wheels must end in `.whl`, follow PEP 427 naming, and be served with CORS
headers (our own Netlify origin is fine).

**Why spaCy is impossible here:** micropip only installs pure-Python wheels or
wheels compiled for Pyodide; spaCy's dependencies (`blis`, `thinc`, `cymem`,
`preshed`, `murmurhash`, `srsly`) are C/Cython and are not built for Pyodide.
