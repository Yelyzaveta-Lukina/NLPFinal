# Web Workers (MDN)

Source: https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Using_web_workers

```js
const myWorker = new Worker("worker.js");
// with bundlers: new Worker(new URL("worker.js", import.meta.url));
myWorker.postMessage([first.value, second.value]);
myWorker.onmessage = (e) => { result.textContent = e.data; };
myWorker.terminate();
worker.onerror = (error) => { console.log(`Worker error: ${error.message}`); throw error; };
```

- Data is **copied (structured clone)**, not shared.
- Workers **can't touch the DOM** or `window`.
- Workers (and sub-workers) must be **same-origin** with the page.
- `onerror` receives an `ErrorEvent` (`message`, `filename`, `lineno`).

Pyodide-specific (from Pyodide docs): create it as a **module worker** —
`new Worker("./webworker.mjs", { type: "module" })`. Classic `importScripts`
workers are not supported by current Pyodide.

UI contract with `pyodide-engineer`: worker posts `{ready:true}` once, then
answers `{id, text}` with `{id, result}` or `{id, error}`. Disable the
"Analyze" button until ready; show progress text while loading.
