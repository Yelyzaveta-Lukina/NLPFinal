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
`nltk_data` folder; in code, `nltk.data.path.insert(0, path)` does the same.

## Manual install

1. Create `nltk_data/` with subfolders such as `corpora`, `tokenizers`,
   `sentiment`, `taggers`, `stemmers`, `models`, ...
2. Download packages from https://www.nltk.org/nltk_data/
3. Unzip into the matching subfolder (e.g. `brown.zip` → `nltk_data/corpora/brown`).
4. Point `NLTK_DATA` at the top-level folder.

## Packages this project needs

| Package | Folder | Zip size (measured) |
|---|---|---|
| `punkt_tab` | `tokenizers/` | ~4.2 MB (all languages; browser only needs `english/`) |
| `stopwords` | `corpora/` | ~40 KB |
| `vader_lexicon` (optional) | `sentiment/` | ~92 KB |

```bash
python -m nltk.downloader -d ./nltk_data punkt_tab stopwords
```

## Gotcha (NLTK 3.10.x, found locally)

Downloads through an HTTP proxy are refused ("Security Violation … refusing a
proxied fetch") unless `NLTK_ALLOW_PROXIED_URLOPEN=1` is set. Vendor the small
`nltk_data/` folder into the repo to avoid network downloads in builds and in
Pyodide.
