# Wireframes, states and copy deck

Owned by `ux-designer`. Implemented in `site/` by `frontend-engineer`.
Sources for the rules: `knowledge/ux-designer/` (chart choices, WCAG 2.2 SC 1.4.3,
Google developer style highlights).

## Goals

1. A student sees, in under 10 seconds, which skills postings ask for most.
2. Every result says **which library produced it** (NLTK, spaCy, or both).
3. You can paste your own posting and get skills, phrases and tone without
   anything leaving your browser.

## Page map

```text
index.html
┌ header ─────────────────────────────────────────────────────────────┐
│ Job Posting Skills Finder     Dashboard · Analyze your posting · Resources │
└─────────────────────────────────────────────────────────────────────┘
[ Demo data banner — only when meta.data_kind == "synthetic-demo" ]
[ How to read this page: (NLTK) counted with NLTK · (spaCy) found with spaCy · (spaCy + NLTK) both ]
[ Summary: 1,000 postings · 120 skills found · average tone +0.14 ]

Dashboard grid (1 column < 900 px, 2 columns ≥ 900 px)
 1 Most in-demand skills        (spaCy + NLTK)  bar, top 20, filter: job title
 2 Common skill phrases         (NLTK)          ranked list, toggle "only phrases in the skill list"
 3 Skill phrases from noun chunks (spaCy)       ranked list
 4 Tone of postings             (NLTK)          bar of positive / neutral / negative + by job title
 5 Companies mentioned          (spaCy)         bar, top 15 + table vs company column
 6 Locations mentioned          (spaCy)         bar, top 15
 7 Job titles                   (spaCy)         bar, top 15
 8 Required vs nice to have     (spaCy)         100% stacked bar, top 12 skills
 9 Most common words            (NLTK)          bar, top 20
10 See spaCy at work            (spaCy)         displaCy entity highlights, example picker
11 How accurate is this?        (spaCy, NLTK)   tables from eval.json

Analyze your posting (section #analyze)
 [ privacy note ]  [ textarea, 20,000 characters max ]  [ character count ]
 [ Analyze ] [ Try an example ] [ Clear ]   status line (aria-live)
 Results: highlighted text · skills found · skills the market asks for that are missing
          · top words (NLTK) · repeated phrases (NLTK) · tone (NLTK VADER)
footer: data attribution (TASL) · data kind · Resources · GitHub
resources.html: every link the project relies on, grouped
```

## Charts

- Ranked data: horizontal bars sorted descending (`indexAxis: 'y'`), axis
  "% of postings", subtitle "N = {n} postings". No pies, no word clouds.
- Required vs nice to have: 100% stacked horizontal bars.
- Each canvas has `role="img"` and an `aria-label` naming the top 3 values,
  plus a **Show the numbers** `<details>` table with the same values.

## Color (one meaning per color, never color alone)

| Meaning | Color | Text label always shown |
|---|---|---|
| NLTK result | `#0072B2` (blue) | badge "NLTK" |
| spaCy result | `#A63D00` (dark vermillion) | badge "spaCy" |
| both libraries | `#5B3A8E` (purple) | badge "spaCy + NLTK" |
| required / nice to have / not stated | `#009E73` / `#E69F00` / `#A0A0A0` | legend + table |
| tone positive / neutral / negative | `#56B4E9` / `#A0A0A0` / `#CC79A7` | legend + table |

Badge text is white on these colors; each pair is at least 4.5:1 (blue
5.2:1, vermillion 6.4:1, purple 8.6:1, computed with the WCAG relative-luminance formula). Highlights in the analyzer use a tint,
an underline **and** a small label (skill or title).

## States

| View | Loading | Empty | Error |
|---|---|---|---|
| Dashboard card | "Loading…" skeleton text | "No results in this sample." | "We couldn't load {file}. Try reloading the page." |
| Data version | — | — | "This page expects data version 1 but found {v}. Rebuild the site." |
| Analyzer: not started | "Python loads when you start typing or press Analyze (about 15 MB the first time)." | | |
| Analyzer: loading | "Loading Python in your browser… {step}" with a progress bar | | |
| Analyzer: ready | "Ready. Paste a posting and press Analyze." | | |
| Analyzer: analyzing | "Analyzing…", button disabled | | |
| Analyzer: empty input | | "Paste a job posting first." | |
| Analyzer: long input | | | "Only the first 20,000 characters were analyzed." |
| Analyzer: failed | | | "We couldn't load Python in your browser. Your browser may be offline, blocking the Pyodide download (cdn.jsdelivr.net), or too old. The dashboard above still works." + **Try again** |
| Analyzer: no Worker support | | | "Your browser doesn't support Web Workers, so the live analyzer can't run." |

## Copy deck

- Title: **Job Posting Skills Finder**
- Tagline: "See which skills job postings ask for most — found with spaCy, counted with NLTK."
- Demo banner: "**Demo data.** These charts use {n} fictional job postings generated
  for this project, not real LinkedIn postings. They show how the app works,
  not what the job market looks like. See the README to build it with the real dataset."
- Skills card: "Most in-demand skills" · "{pct}% of {n} postings mention {skill}."
  · method line: "spaCy's EntityRuler finds skills in each posting; NLTK's
  FreqDist counts how many postings mention each one."
- Phrases card: "Common skill phrases" · method: "NLTK collocations: two- and
  three-word phrases that appear together more often than chance (likelihood
  ratio), counted sentence by sentence." · tag "In skill list" / "New candidate".
- Noun chunks card: "Skill phrases from noun chunks" · method: "spaCy's parser
  finds noun phrases; known skills and names are left out."
- Tone card: "Tone of postings" · method: "NLTK's VADER scores each sentence
  from -1 (negative) to +1 (positive); a posting's tone is the average." ·
  caveat: "VADER was built for social media text, so treat this as a rough signal."
- Companies: "Companies mentioned" · "spaCy named entities labelled ORG."
- Locations: "Locations mentioned" · "spaCy named entities labelled GPE/LOC; 'Austin' and 'Austin, TX' are merged."
- Titles: "Job titles" · "spaCy EntityRuler patterns matched in each posting's title."
- Required: "Required vs nice to have" · "spaCy reads the sentence around each skill:
  'must', 'required' or 'N+ years' → required; 'a plus', 'preferred', 'nice to have' → nice to have."
- Analyzer heading: "Analyze your own posting"
- Privacy note: "Your text stays in your browser. Python (Pyodide) runs NLTK on
  your device; nothing is uploaded."
- Analyzer method note: "In the browser, skills and titles are found by matching
  the same pattern lists spaCy uses at build time (spaCy itself can't run in a browser)."
