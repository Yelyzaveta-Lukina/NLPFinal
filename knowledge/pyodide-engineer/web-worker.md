# Pyodide in a Web Worker

Source: https://pyodide.org/en/stable/usage/webworker.html

Why: long synchronous Python blocks the UI; a worker keeps the page responsive.

Limits:
- Worker and main thread can't share globals; **a worker cannot touch the DOM**.
- **Pyodide requires a module-type worker** (`pyodide.asm.mjs` is an ES module).
  **Classic workers using `importScripts()` are not supported.** Older tutorials
  that use `importScripts` are wrong for this version.

## Worker (verbatim)

```javascript
// webworker.mjs
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

let pyodideReadyPromise = loadPyodide();

self.onmessage = async (event) => {
  // make sure loading is done
  const pyodide = await pyodideReadyPromise;
  const { id, python, context } = event.data;
  // Now load any packages we need, run the code, and send the result back.
  await pyodide.loadPackagesFromImports(python);
  // make a Python dictionary with the data from `context`
  const dict = pyodide.globals.get("dict");
  const globals = dict(Object.entries(context));
  try {
    // Execute the python code in this context
    const result = await pyodide.runPythonAsync(python, { globals });
    self.postMessage({ result, id });
  } catch (error) {
    self.postMessage({ error: error.message, id });
  }
};
```

## Main-thread API (verbatim, abridged comments)

```javascript
// workerApi.mjs
function getPromiseAndResolve() {
  let resolve;
  let promise = new Promise((res) => { resolve = res; });
  return { promise, resolve };
}
let lastId = 1;
function getId() { return lastId++; }

function requestResponse(worker, msg) {
  const { promise, resolve } = getPromiseAndResolve();
  const idWorker = getId();
  worker.addEventListener("message", function listener(event) {
    if (event.data?.id !== idWorker) { return; }
    worker.removeEventListener("message", listener);
    const { id, ...rest } = event.data;
    resolve(rest);
  });
  worker.postMessage({ id: idWorker, ...msg });
  return promise;
}

const pyodideWorker = new Worker("./webworker.mjs", { type: "module" });

export function asyncRun(script, context) {
  return requestResponse(pyodideWorker, { context, python: script });
}
```

## Project adaptation

- Don't send arbitrary Python from the page. The worker should load
  `analyzer.py` once and expose one message type: `{id, text}` → JSON result
  (tokens, top words, bigrams, matched skills/titles with char offsets).
- In the worker init: `loadPyodide()` → `loadPackage("nltk")` → fetch and
  `unpackArchive` `nltk_data.zip` → fetch `patterns/*.jsonl` → post `{ready:true}`.
- Show a "Loading Python…" state until `ready`; first load is several MB.
