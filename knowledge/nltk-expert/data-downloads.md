# Installing NLTK data

Source: https://www.nltk.org/data.html

## Ways to install

- Interactive: `>>> import nltk` then `>>> nltk.download()` (or
  `nltk.download('punkt_tab')` for one package).
- Command line: `python -m nltk.downloader all`
- Central install: `sudo python -m nltk.downloader -d /usr/local/share/nltk_data all`
- **`-d DIR`** installs to another location — then set `NLTK_DATA` to it.

## Search locations

Recommended system locations: `C:\nltk_data` (Windows),
`/usr/local/share/nltk_data` (Mac), `/usr/share/nltk_data` (Unix). Set the
**`NLTK_DATA`** environment variable to point to a non-default top-level
`nltk_data` folder; in code, set `nltk.data.path`. (Use `nltk.data.path[:] = [...]`, not `insert(0, ...)`: NLTK's `find()` prefers an unzipped package in *any* path entry over our zips, so a stray `~/nltk_data` would silently win — found by the test suite; the code does this in `analyzer.init()`.)

## Manual install

1. Create `nltk_data/` with subfolders such as `corpora`, `tokenizers`,
   `sentiment`, `taggers`, `stemmers`, `models`, ...
2. Download packages from https://www.nltk.org/nltk_data/
3. Unzip into the matching subfolder (e.g. `brown.zip` → `nltk_data/corpora/brown`).
4. Point `NLTK_DATA` at the top-level folder.

## Packages this project needs

Already **vendored** in the repo as English-only zips (`nltk_data/README.md`):

| Package | Repo file | Size | Full download |
|---|---|---|---|
| `punkt_tab` | `nltk_data/tokenizers/punkt_tab.zip` (`english/` only) | 103 KB | ~4.3 MB, all languages |
| `stopwords` | `nltk_data/corpora/stopwords.zip` (`english` only) | 1 KB | ~38 KB |
| `vader_lexicon` | `nltk_data/sentiment/vader_lexicon.zip` (unchanged, MIT) | 90 KB | same |

Only to rebuild them: `python -m nltk.downloader -d /tmp/nd punkt_tab stopwords vader_lexicon`,
then re-zip the English parts.

## Gotcha (only if upgrading to NLTK 3.10.x, found locally)

Downloads through an HTTP proxy are refused ("Security Violation … refusing a
proxied fetch") unless `NLTK_ALLOW_PROXIED_URLOPEN=1` is set. Vendor the small
`nltk_data/` folder into the repo to avoid network downloads in builds and in
Pyodide.
