# Final report outline (project)

1. Problem and users (from `docs/01-use-case.md`)
2. Data: source, license, sampling, cleaning (from `data/README.md`)
3. Method — NLTK: tokenizing, stopwords/boilerplate, FreqDist, collocations
4. Method — spaCy: pipeline diagram, EntityRuler before NER, PhraseMatcher, noun chunks, dependency rules
5. How they work together (the discover → recognize → count loop)
6. Architecture on Netlify (build-time Python, static JSON, Pyodide NLTK) and its limits
7. Results: top skills, phrases, companies, locations, titles (screenshots)
8. Evaluation: P/R/F tables, ablation, collocation measure comparison, error analysis
9. Limitations and future work
10. Attribution and references (official docs links)

Slides: 10–12, one idea each; live demo of the analyzer.
