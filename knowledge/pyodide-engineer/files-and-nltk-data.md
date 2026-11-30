# Files in Pyodide and shipping nltk_data

Source: https://pyodide.org/en/stable/usage/accessing-files.html

Pyodide has an in-memory virtual file system (Emscripten FS, `pyodide.FS`);
the home directory is `/home/pyodide`. It is reset on page reload.

## Getting files in (browser)

```javascript
let zipResponse = await fetch("myfiles.zip");
let zipBinary = await zipResponse.arrayBuffer();
pyodide.unpackArchive(zipBinary, "zip");
```

From Python:

```javascript
await pyodide.runPythonAsync(`
  from pyodide.http import pyfetch
  response = await pyfetch("https://some_url/myfiles.zip")
  await response.unpack_archive()
`)
```

Persistence / native folders: `pyodide.mountNativeFS(path, directoryHandle)`
(File System Access API, browser) and `pyodide.mountNodeFS(...)` (Node). Not
needed for us.

## Project recipe — NLTK data

The repo vendors `nltk_data/` (see `nltk_data/README.md`); the build zips it
into `site/nltk_data.zip`. Its layout keeps NLTK's own zips **zipped** — NLTK
reads them directly (`nltk.data.find` searches zip files; verified locally):

```text
corpora/stopwords.zip        stopwords/english + README      1 KB
tokenizers/punkt_tab.zip     punkt_tab/english/ + README   103 KB
sentiment/vader_lexicon.zip  (optional)                     90 KB
```

Worker init:

```javascript
const buf = await (await fetch("/nltk_data.zip")).arrayBuffer();
pyodide.unpackArchive(buf, "zip", { extractDir: "/home/pyodide/nltk_data" });
await pyodide.runPythonAsync(`
import nltk
nltk.data.path[:] = ["/home/pyodide/nltk_data"]   # only our data; see analyzer.init()
from nltk.corpus import stopwords
assert "the" in stopwords.words("english")
`);
```

Never call `nltk.download()` in the browser. Ship everything as static files.
