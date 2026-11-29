// Pyodide + NLTK analyzer worker (module worker). Owned by pyodide-engineer.
//
// Protocol (page <-> worker):
//   page -> {type: "init", base}                      start loading (once)
//   worker -> {type: "progress", step}                 loading steps
//   worker -> {ready: true, versions: {...}}            ready to analyze
//   worker -> {fatal: "message"}                        loading failed
//   page -> {id, text}                                  analyze one posting
//   worker -> {id, result} | {id, error}                result = JSON string (schemas/analyzer_result.schema.json)
//
// Pyodide v314.0.8 from its CDN by default; NLTK 3.9.4 via loadPackage("nltk")
// (pulls in `regex`). NLTK data comes from our own site (nltk_data.zip); nothing
// calls nltk.download() or micropip. spaCy is not available in Pyodide.

const DATA_DIR = "/home/pyodide/nltk_data";
const siteUrl = (path) => new URL(`../${path}`, import.meta.url).href;

let pyodide = null;
let initPromise = null;

function progress(step) {
  self.postMessage({ type: "progress", step });
}

async function fetchOk(path, kind) {
  const res = await fetch(siteUrl(path));
  if (!res.ok) throw new Error(`Could not fetch ${path} (HTTP ${res.status})`);
  return kind === "buffer" ? res.arrayBuffer() : res.text();
}

async function init(base) {
  const t0 = performance.now();
  progress("Downloading Python (Pyodide)…");
  const { loadPyodide } = await import(`${base}pyodide.mjs`);
  pyodide = await loadPyodide({ indexURL: base });
  progress("Loading NLTK…");
  await pyodide.loadPackage("nltk", { messageCallback: () => {} });
  progress("Loading NLTK data and skill lists…");
  const [zip, cleaning, analyzer, skills, titles] = await Promise.all([
    fetchOk("nltk_data.zip", "buffer"),
    fetchOk("py/text_cleaning.py"),
    fetchOk("py/analyzer.py"),
    fetchOk("patterns/skills.jsonl"),
    fetchOk("patterns/job_titles.jsonl"),
  ]);
  pyodide.unpackArchive(zip, "zip", { extractDir: DATA_DIR });
  pyodide.FS.writeFile("/home/pyodide/text_cleaning.py", cleaning);
  pyodide.FS.writeFile("/home/pyodide/analyzer.py", analyzer);
  pyodide.globals.set("SKILLS_JSONL", skills);
  pyodide.globals.set("TITLES_JSONL", titles);
  progress("Starting the analyzer…");
  const nltkVersion = await pyodide.runPythonAsync(`
import sys
if "/home/pyodide" not in sys.path:
    sys.path.insert(0, "/home/pyodide")
import nltk
import analyzer
analyzer.init("${DATA_DIR}")
MATCHER = analyzer.PhraseMatcher.from_jsonl(SKILLS_JSONL, TITLES_JSONL)
analyzer.analyze("Warm-up: Python and SQL are required.", MATCHER)
nltk.__version__
`);
  return {
    pyodide: pyodide.version,
    nltk: nltkVersion,
    python: pyodide.runPython("import sys; sys.version.split()[0]"),
    load_ms: Math.round(performance.now() - t0),
  };
}

self.onmessage = async (event) => {
  const msg = event.data || {};
  if (msg.type === "init") {
    if (!initPromise) initPromise = init(msg.base);
    try {
      const versions = await initPromise;
      self.postMessage({ ready: true, versions });
    } catch (err) {
      initPromise = null;
      self.postMessage({ fatal: String(err && err.message ? err.message : err) });
    }
    return;
  }
  const { id, text } = msg;
  try {
    if (!initPromise) throw new Error("Analyzer not initialized");
    await initPromise;
    pyodide.globals.set("_TEXT", String(text ?? ""));
    const result = pyodide.runPython("analyzer.analyze(_TEXT, MATCHER)");
    self.postMessage({ id, result });
  } catch (err) {
    self.postMessage({ id, error: String(err && err.message ? err.message : err) });
  }
};
