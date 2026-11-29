# Getting started

Source: https://pyodide.org/en/stable/usage/quickstart.html

- CDN: `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.js`
  (ES module: `.../full/pyodide.mjs`). Pyodide now uses Python-version-based
  numbering (314 → Python 3.14). **Pin the exact version** in our code.
- `let pyodide = await loadPyodide();` — async; returns the Pyodide namespace.
- `pyodide.runPython(code)` returns the value of the last expression, converted
  to JS. Use `runPythonAsync` for code with top-level `await` (see js-api.md).
- Python globals from JS: `pyodide.globals.get("x")`, `pyodide.globals.set("x", value)`.
- JS from Python: `import js` (e.g. `js.document.createElement("div")` — main
  thread only; not available in a worker).
- Convert a Python proxy to JS: `pyodide.globals.get('x').toJs();`

```html
<!doctype html>
<html>
  <head>
      <script src="https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.js"></script>
  </head>
  <body>
    Pyodide test page <br>
    Open your browser console to see Pyodide output
    <script type="text/javascript">
      async function main(){
        let pyodide = await loadPyodide();
        console.log(pyodide.runPython(`
            import sys
            sys.version
        `));
        pyodide.runPython("print(1 + 2)");
      }
      main();
    </script>
  </body>
</html>
```

Project rule: return plain data from Python with `json.dumps(...)` and
`JSON.parse` it in JS — avoids PyProxy lifetime/memory leaks and `toJs` edge cases.
