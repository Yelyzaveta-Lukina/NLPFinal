# JavaScript API (signatures)

Source: https://pyodide.org/en/stable/usage/api/js-api.html

## `loadPyodide(options={})`

Useful options: `indexURL`, `packages` (string[] to preload, e.g. `["nltk"]`),
`stdout(msg)`, `stderr(msg)`, `stdin()`, `env`, `args`, `lockFileURL`,
`lockFileContents`, `packageBaseUrl`, `packageCacheDir`, `stdLibURL`,
`jsglobals`, `fsInit(FS, info)`, `checkAPIVersion`, `enableRunUntilComplete`.
Deprecated: `convertNullToNone`, `fullStdLib`, `pyproxyToStringRepr`, `toJsLiteralMap`.

## Methods

- `async pyodide.loadPackage(names, { messageCallback, errorCallback, checkIntegrity })`
  → `Promise<PackageData[]>`; `names`: `string | string[] | PyProxy`.
- `async pyodide.runPythonAsync(code, { globals, locals, filename, dedent })` → `Promise<any>`.
- `pyodide.runPython(code, options)` — synchronous version.
- `pyodide.unpackArchive(buffer, format, { extractDir })` — `buffer`:
  `ArrayBuffer | TypedArray`; `format` e.g. `"zip"`, `"tar"`.
- `pyodide.FS` — alias of the Emscripten File System API.
- `pyodide.globals` — PyProxy of the Python global namespace.
- `pyodide.toPy(obj, { depth, defaultConverter })` — JS → Python.
- `pyodide.version` — Pyodide version string.

Tip: `loadPyodide({ packages: ["nltk"] })` loads NLTK during startup in one step.
