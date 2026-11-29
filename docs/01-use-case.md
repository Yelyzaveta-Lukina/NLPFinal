# 01 — Use case: Job Posting Skills Finder

> A web app that reads thousands of real job postings and turns them into a
> clear picture of the job market: **which skills employers ask for most, which
> skill phrases keep coming up, and which companies, locations and job titles
> appear** — built with **NLTK and spaCy together** and deployed on **Netlify**.

---

## 1. The problem

Job postings are long, repetitive, unstructured text. A student or job seeker
reading them one by one can't easily answer questions like:

- "What skills do *Data Analyst* postings ask for most often?"
- "Is it 'machine learning' or 'deep learning' that shows up more?"
- "Which companies are hiring, and where?"
- "What's actually required versus just 'nice to have'?"

Answering these needs NLP: tokenizing and counting words across a corpus,
finding multi-word phrases, and recognizing names of skills, companies,
places and job titles inside free text.

## 2. What the app does

1. **Reads job postings** — a cleaned, fixed sample (~3,000) from a public
   LinkedIn job postings dataset (see [04-dataset.md](04-dataset.md)).
2. **Processes every posting with spaCy** — finds skills and job titles
   (rule-based EntityRuler/PhraseMatcher), companies and locations (named
   entity recognition), lemmas, noun chunks, and whether a skill is
   required or preferred (dependency parse).
3. **Analyzes the whole corpus with NLTK** — tokenizes, removes stopwords and
   job-ad boilerplate, counts skill and word frequency, and discovers common
   two- and three-word skill phrases (collocations).
4. **Publishes the results** as a fast, static dashboard on Netlify.
5. **(Optional) Analyzes a posting you paste in**, live in the browser, using
   NLTK (via Pyodide) and the same skill/title lists spaCy used.

## 3. Who it is for

| User | What they get |
|---|---|
| **Students and job seekers** | Which skills to learn for a target role; how roles differ |
| **Career advisors / instructors** | Evidence for what to teach or recommend |
| **Recruiters / hiring managers** | How their postings compare with the market's wording |
| **Our course (NLP final project)** | A clear demo of NLTK and spaCy each doing what they do best, in one app |

## 4. What the user sees

| Screen / panel | Content | Example |
|---|---|---|
| **Most in-demand skills** | Top skills ranked by % of postings that mention them; filter by job title, experience level, remote | Python 62%, SQL 58%, Communication 41% |
| **Common skill phrases** | Top bigrams/trigrams found statistically (collocations) | "machine learning", "project management", "data visualization" |
| **Companies** | Most frequently mentioned / hiring companies | Bar chart of top 20 companies |
| **Locations** | Cities, states and countries mentioned | "Austin, Texas", "New York, NY", Remote |
| **Job titles** | Most common normalized job titles | Data Analyst, Software Engineer, Project Manager |
| **Skills by job title** | Per-title skill breakdown | Data Scientist → Python, ML, SQL, Statistics |
| **Required vs preferred** | Split of each skill into "required" and "nice to have" mentions | AWS: 35% required / 65% preferred |
| **Analyze a posting** (optional) | Paste text → highlighted skills, titles, top words, phrases | Live, in the browser |

Every chart notes the data source and sample size (CC BY-SA attribution).

## 5. NLTK vs spaCy — who does what

The app is designed so each library does what it is best at, and they hand
results to each other.

| Feature the user sees | NLTK does | spaCy does |
|---|---|---|
| Most in-demand skills | Counts how many postings mention each skill (`FreqDist`, document frequency); per-title counts (`ConditionalFreqDist`) | **Finds** the skills in each posting (EntityRuler / PhraseMatcher, case-insensitive, with aliases like ML → machine learning) |
| Common skill phrases | **Discovers** phrases with bigram/trigram collocations (likelihood ratio, PMI) after tokenizing and stopword removal | Noun chunks give a second, linguistic list of candidate phrases; confirmed phrases become new matcher patterns |
| Companies | — | Named entities labelled `ORG` |
| Locations | — | Named entities labelled `GPE` / `LOC`, adjacent ones joined ("Austin, Texas") |
| Job titles | Counts the most common titles | EntityRuler `JOB_TITLE` patterns (e.g. "(senior) data analyst/engineer/scientist") |
| Required vs preferred | — | Dependency parse and sentence context ("is a plus", "preferred") |
| Clean vocabulary | Tokenizing, stopwords, job-ad boilerplate filter | Lemmas ("databases" → "database", "managing" → "manage") |
| Live "Analyze a posting" | Runs in the browser through Pyodide (tokenize, stopwords, frequency, bigrams) | Not available in the browser; its skill/title pattern files are reused for matching |

**The hand-off loop:** NLTK collocations *discover* candidate skill phrases →
we confirm them → they become spaCy patterns → spaCy *recognizes* them in every
posting → NLTK *counts* them across the corpus.

Details: [02-nltk.md](02-nltk.md), [03-spacy.md](03-spacy.md).

## 6. How it runs on Netlify (short version)

Netlify can only run Python **during the build**, and spaCy can't run in the
browser. So the Netlify build runs the Python pipeline (spaCy + NLTK) on the
dataset and writes JSON files; the deployed site is a static dashboard that
reads them. The optional live analyzer runs NLTK in the user's browser with
Pyodide. Full reasoning: [05-netlify-architecture.md](05-netlify-architecture.md).

## 7. Scope and limits

**In scope:** English postings; a fixed, reproducible sample; skills from a
curated list plus discovered phrases; evaluating spaCy's company/location
output against the dataset's own columns.

**Out of scope / limits:** live scraping of job sites; salary prediction;
full spaCy NER on pasted text (browser can't run spaCy); perfect skill
coverage (the skill list is curated, so rare or new skills may be missed).

## 8. Success criteria

- Dashboard shows all five views (skills, phrases, companies, locations,
  titles) from real data, deployed on a public Netlify URL.
- Both NLTK and spaCy are used in the same pipeline, each for its strength.
- Reported quality numbers: e.g. precision/recall of spaCy companies and
  locations vs the dataset columns on a checked subset, and a hand-checked
  sample of extracted skills.
- Netlify build finishes in a few minutes, and the site loads fast.
