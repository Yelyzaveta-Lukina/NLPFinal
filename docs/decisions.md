# Decision log

Owned by `orchestrator`. One row per decision.

| Date | Decision | Why | Owner |
|---|---|---|---|
| 2026-11-29 | Everything runs on Netlify: NLTK + spaCy at build time → static JSON; NLTK live in the browser via Pyodide | Netlify Functions can't run Python; Pyodide can't run spaCy | human lead |
| 2026-11-29 | Pin `nltk==3.9.4` in the build (was `3.10.*`) | Same version as Pyodide's built-in NLTK → identical build and browser results; verified on Python 3.12 | human lead |
| 2026-11-29 | Python 3.12 on Netlify; exact pins in root `requirements.txt` | spaCy 3.8.18 has cp312 `manylinux_2_28` wheels; full install verified in ~20 s | human lead |
| 2026-11-29 | Vendor English-only `nltk_data/` (stopwords, punkt_tab, VADER zips, ~195 KB) | No downloads at build or in the browser; NLTK reads zips directly; same files ship to Pyodide | human lead |
| 2026-11-29 | Collocations: per-sentence `from_documents`, stopwords filtered after pairing | Removes fake pairs across stopwords and across postings (verified) | human lead |
| 2026-11-29 | Don't add `netlify.toml` until `pipeline/build.py` exists | A build command pointing at a missing file fails every deploy | human lead |
