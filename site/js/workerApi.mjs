// Main-thread API for the Pyodide worker. Owned by pyodide-engineer.
// The UI only uses these functions; it never touches Python directly.

export const PYODIDE_VERSION = "314.0.8";
const CDN_BASE = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;

/**
 * Where to load Pyodide from. Default: the pinned jsDelivr CDN.
 * For offline testing you can self-host a copy on the SAME origin and open the
 * page with ?pyodide=/path/to/pyodide/ (only same-origin absolute paths are
 * accepted, so a link can't make the worker load a foreign script).
 */
export function pyodideBase(search = globalThis.location?.search ?? "") {
  const override = new URLSearchParams(search).get("pyodide");
  if (override && /^\/(?!\/)[\w./-]*\/$/.test(override) && !override.includes("..")) return override;
  return CDN_BASE;
}

let worker = null;
let readyPromise = null;
let lastId = 0;

export function workersSupported() {
  return typeof Worker !== "undefined";
}

/** Start loading Pyodide + NLTK once. Resolves with version info, rejects on failure. */
export function initAnalyzer(onProgress = () => {}) {
  if (readyPromise) return readyPromise;
  readyPromise = new Promise((resolve, reject) => {
    try {
      worker = new Worker(new URL("./webworker.mjs", import.meta.url), { type: "module" });
    } catch (err) {
      reject(err);
      return;
    }
    const onMessage = (event) => {
      const d = event.data || {};
      if (d.type === "progress") onProgress(d.step);
      else if (d.ready) { worker.removeEventListener("message", onMessage); resolve(d.versions); }
      else if (d.fatal) { worker.removeEventListener("message", onMessage); reject(new Error(d.fatal)); }
    };
    worker.addEventListener("message", onMessage);
    worker.addEventListener("error", (e) => reject(new Error(e.message || "Worker failed to start")));
    worker.postMessage({ type: "init", base: pyodideBase() });
  });
  readyPromise.catch(() => {
    if (worker) worker.terminate();
    worker = null;
    readyPromise = null; // allow "Try again"
  });
  return readyPromise;
}

/** Analyze one text. Resolves with the parsed analyzer result object. */
export async function analyzeText(text) {
  await initAnalyzer();
  const id = ++lastId;
  return new Promise((resolve, reject) => {
    const listener = (event) => {
      if (event.data?.id !== id) return;
      worker.removeEventListener("message", listener);
      if (event.data.error) reject(new Error(event.data.error));
      else resolve(JSON.parse(event.data.result));
    };
    worker.addEventListener("message", listener);
    worker.postMessage({ id, text });
  });
}
