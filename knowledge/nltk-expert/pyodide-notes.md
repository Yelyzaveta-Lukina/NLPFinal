# Running NLTK in the browser with Pyodide

For the "Analyze your own posting" feature: tokenize, filter stopwords, count
with `FreqDist` and find collocations on pasted job-posting text, all inside
the user's browser.

Sources (fetched Nov 2026, Pyodide docs version **314.0.8**):
- Packages built in Pyodide: https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- Loading packages: https://pyodide.org/en/stable/usage/loading-packages.html
- micropip API: https://micropip.pyodide.org/en/stable/project/api.html
- File system: https://pyodide.org/en/stable/usage/file-system.html
- Accessing files: https://pyodide.org/en/stable/usage/accessing-files.html
- JS API (`unpackArchive`, `loadPackage`): https://pyodide.org/en/stable/usage/api/js-api.html
- Downloading and deploying: https://pyodide.org/en/stable/usage/downloading-and-deploying.html
- Web worker: https://pyodide.org/en/stable/usage/webworker.html
- NLTK data install: https://www.nltk.org/data.html
- `nltk.data` module: https://www.nltk.org/api/nltk.data.html

"Verified locally" = we ran it in Pyodide 314.0.8 under Node 22 (npm
`pyodide@314.0.8`) or in CPython (NLTK 3.9.4 on Python 3.12, 3.10.4 on 3.13), Nov 2026.

## 1. Which NLTK you get

- NLTK is a **built-in Pyodide package**: version **3.9.4**. The build pins the
  same `nltk==3.9.4`, so results match exactly. Everything this project uses — `word_tokenize`, `stopwords`,
  `FreqDist`, `ConditionalFreqDist`, `BigramCollocationFinder`, measures, VADER —
  exists in both.
- From the official `pyodide-lock.json` (verified locally): `nltk 3.9.4`,
  file `nltk-3.9.4-py3-none-any.whl`, **depends: `regex`** (built in as
  `regex-2026.3.32-cp314-cp314-pyemscripten_2026_0_wasm32.whl`). Python is 3.14.2.
- **`import nltk` fails without `regex`** (verified locally: `ModuleNotFoundError:
  No module named 'regex'` raised from `nltk/tokenize/casual.py`). So never copy
  the NLTK wheel in by hand — let Pyodide resolve the dependency.

## 2. Loading NLTK: `loadPackage` vs `micropip`

Docs: `pyodide.loadPackage()` loads "packages built with Pyodide" with "less
overhead but more limited functionality". `micropip.install()` handles pure-Python
wheels from PyPI plus Pyodide's wasm wheels, with dependency resolution. The docs
recommend micropip except "when optimizing for size, not wanting to install the
`micropip` package, and not needing package installation from PyPI".

**Our choice: `loadPackage("nltk")`.** NLTK and `regex` are both in the
Pyodide distribution, so we need no PyPI and no micropip.

```javascript
// in the module Web Worker
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";
const pyodide = await loadPyodide({ packages: ["nltk"] });   // or: await pyodide.loadPackage("nltk")
```

The micropip equivalent (not needed for us):

```python
import micropip
await micropip.install("nltk")   # signature: install(requirements, keep_going=False, deps=True, ...)
```

Not verified here: whether `micropip.install("nltk")` takes the Pyodide build
or the PyPI wheel; the micropip API page doesn't say. `loadPackage` avoids the
question.

## 3. Getting stopwords, punkt and VADER without `nltk.download()`

`nltk.download()` fetches from GitHub over the network; in the browser it would
need CORS and a working socket layer, and in a worker it isn't needed. Ship the
data as **static files from our own Netlify site** instead.

### How NLTK finds data (nltk.org)

- `nltk.data.path` is "a list of directories where the NLTK data package might
  reside", searched in order. Set `NLTK_DATA` or insert a path in code.
- `nltk.data.find(resource_name)` **searches directories and zip files**:
  "If any element of `nltk.data.path` has a `.zip` extension, it is assumed to
  be a zipfile", and a missing name is retried as `p.zip/p` (e.g.
  `corpora/stopwords` → `corpora/stopwords.zip/stopwords/`).
- A missing resource raises `LookupError` with downloader instructions.
- Manual install layout (nltk.org/data.html): `nltk_data/corpora/`,
  `nltk_data/tokenizers/`, `nltk_data/sentiment/`, … with each package unzipped
  (or zipped) in its subfolder.

So the zips can stay zipped. Verified locally with `nltk.data.path` set to
**only** our folder — stopwords (198 words), `word_tokenize`, `FreqDist`,
bigram collocations and VADER all worked from:

```text
nltk_data/
  corpora/stopwords.zip        (stopwords/english only)          1.2 KB
  tokenizers/punkt_tab.zip     (punkt_tab/english only)        103 KB
  sentiment/vader_lexicon.zip  (optional, as distributed)       90 KB
```

These are exactly the files vendored in the repo's `nltk_data/` folder.
Bundled together as `site/nltk_data.zip`: **≈ 196 KB** (versus ~4.2 MB for the
full all-languages `punkt_tab.zip`).

### Getting the files into Pyodide's file system

Pyodide's default FS is **MEMFS**, in memory; "Data stored in MEMFS is lost when
the page is reloaded" (docs). Home directory: `/home/pyodide` (verified). From
the JS API, `pyodide.unpackArchive(buffer, format, { extractDir })` takes an
`ArrayBuffer | TypedArray`:

```javascript
const buf = await (await fetch("/nltk_data.zip")).arrayBuffer();
pyodide.unpackArchive(buf, "zip", { extractDir: "/home/pyodide/nltk_data" });
await pyodide.runPythonAsync(`
import nltk
nltk.data.path[:] = ["/home/pyodide/nltk_data"]   # only our data (see analyzer.init())
`);
```

Alternatives from the docs: `pyodide.FS.writeFile(path, data)` for single files,
or `pyfetch(url)` + `await response.unpack_archive()` from Python. Verified
locally: under Node you must pass `new Uint8Array(buffer)`; a Node `Buffer`
raises "Unknown typed array type 'Buffer'". Browsers pass an `ArrayBuffer` from
`fetch`, so the snippet above is fine there.

## 4. File-system and browser limits

- MEMFS is **not persistent**. Every page load re-downloads and re-unpacks
  `nltk_data.zip`, but the browser HTTP cache makes repeat loads cheap.
  Persistent `IDBFS` (`pyodide.FS.mount(pyodide.FS.filesystems.IDBFS, {}, dir)`
  + `syncfs`) is possible but not worth the complexity for 196 KB.
- The browser can't read `file:///…` paths (Same Origin Policy, per the FAQ).
  Serve everything over HTTP: locally with `python -m http.server -d site`,
  and from Netlify in production.
- The worker has **no DOM**. Return plain JSON (`json.dumps(...)`) to the main thread.
- Run Pyodide in a **module** worker (`new Worker(url, { type: "module" })`).
  The docs say classic `importScripts` workers are not supported.

## 5. Load time and size

Official facts:
- Use the CDN `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/` (the docs
  recommend it, and it is cached by the browser).
- The full self-host distribution is "200+ megabytes", but the browser only
  downloads the core plus the packages you load. Self-hosting needs the
  correct WASM MIME type and CORS headers. For more tips the docs point to
  Emscripten's deployment guide.

Measured locally (npm `pyodide@314.0.8`, uncompressed sizes):

| File | Size |
|---|---|
| `pyodide.asm.wasm` | 9.6 MB |
| `python_stdlib.zip` | 2.5 MB |
| `pyodide.asm.mjs` | 1.25 MB |
| NLTK wheel (`nltk-3.9.4-py3-none-any.whl`, same file on PyPI) | 1.55 MB |
| `regex` wasm wheel | not measured (CDN blocked in our sandbox) |
| our `nltk_data.zip` | 0.2 MB |

- `loadPyodide()` took **~1.7 s** in Node with local files and no network. In a
  browser, add the download time; the CDN serves files compressed, so transfer
  is smaller than the table. **Not verified in a real browser.** Measure it
  with Playwright, show a "Loading Python…" state, and only start loading
  when the user opens the analyzer tab.

## 6. Code shape for our analyzer (runs in the worker)

```python
import json, nltk
nltk.data.path[:] = ["/home/pyodide/nltk_data"]   # only our data (see analyzer.init())
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk import FreqDist
from nltk.collocations import BigramCollocationFinder, BigramAssocMeasures

STOP = set(stopwords.words("english")) | BOILERPLATE     # same list as the build

def analyze(text: str) -> str:
    text = text[:20000]                                   # input cap
    sents = [[t.lower() for t in word_tokenize(s) if t.isalpha()] for s in sent_tokenize(text)]
    words = [t for s in sents for t in s if t not in STOP]   # for FreqDist only
    finder = BigramCollocationFinder.from_documents(sents)   # stopwords kept as gaps, no cross-sentence pairs
    finder.apply_freq_filter(2)                           # one posting is short: 2, not 5
    finder.apply_word_filter(lambda w: w in STOP)         # drop pairs containing stopwords
    return json.dumps({
        "tokens_top": [{"w": w, "n": n} for w, n in FreqDist(words).most_common(20)],
        "bigrams": [{"a": a, "b": b} for a, b in finder.nbest(BigramAssocMeasures.likelihood_ratio, 10)],
    })
```

- **Build bigrams per sentence on the unfiltered tokens, then `apply_word_filter`.** Verified
  locally: removing stopwords first made "machine learning **and** project
  management" yield a fake pair `('learning', 'project')`. With the filter
  applied afterwards, the same text gives only `('machine', 'learning')` and
  `('project', 'management')`. The same rule applies to the build-time code.
- A single posting is a tiny corpus. Collocation scores are weak there, so
  show its bigrams **next to** the corpus-wide `skill_phrases.json` from the build.
- Skill and title matching in the browser uses the phrase patterns from
  `patterns/*.jsonl`. spaCy is not available in Pyodide.
- Keep `BOILERPLATE` in one shared module so build and browser filter the same words.
