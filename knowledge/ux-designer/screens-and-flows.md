# Screens and flows (project)

From `docs/01-use-case.md`.

## Dashboard (precomputed, instant)

1. **Most in-demand skills** — ranked % of postings; filters: job title,
   experience level, remote.
2. **Common skill phrases** — NLTK collocations with a "how measured" tooltip.
3. **Companies** — top 20.
4. **Locations** — cities/states; "Remote" as its own bucket.
5. **Job titles** — top normalized titles.
6. Extras: skills by title, required vs preferred split.

## Analyze your own posting (Pyodide, live)

Paste box → "Analyze" → results: highlighted skills/titles, top words,
top bigrams, "skills you're missing vs. market" comparison.

States to design: loading Python (first visit, several MB), ready, analyzing,
empty input, very long input (cap ~20k chars), error, browser unsupported.

## Constraints

- Static site; no login; nothing leaves the browser (say so near the paste box).
- Footer: data attribution (CC BY-SA) + O*NET credit + "sample of N postings".
- Must work at 360 px width.
