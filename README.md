# Job Posting Skills Finder

An NLP final project: a web app that reads job postings and shows the most
in-demand skills, common skill phrases, and the companies, locations and job
titles they mention. It uses **NLTK and spaCy together** and runs entirely on
**Netlify**.

- **Build time:** Netlify runs `pipeline/build.py` (Python 3.12). spaCy
  (`en_core_web_sm`) and NLTK analyze a sample of job postings and write static
  JSON to `site/data/`.
- **In the browser:** a static dashboard shows the results. "Analyze your own
  posting" runs NLTK in the browser with Pyodide; nothing you paste leaves your device.

## Status

Research and team setup are done; the app code is next.

| Path | What it is |
|---|---|
| `docs/` | research and decisions — start at [docs/README.md](docs/README.md) |
| `CLAUDE.md` | how the AI agent team works |
| `.claude/agents/`, `.claude/skills/`, `knowledge/` | the 14 expert agents, their skills and official-doc notes |
| `requirements.txt` | pinned build dependencies (verified on Python 3.12) |
| `nltk_data/` | vendored English-only NLTK data (stopwords, punkt_tab, VADER) |

## Data

"LinkedIn Job Postings (2023–2024)" by arshkon, Kaggle
(https://www.kaggle.com/datasets/arshkon/linkedin-job-postings), licensed under
CC BY-SA 4.0. The app uses a cleaned sample; derived data is shared under the
same license.
