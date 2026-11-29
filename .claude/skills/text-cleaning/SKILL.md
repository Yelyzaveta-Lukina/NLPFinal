---
name: text-cleaning
description: "Shared rules for cleaning job-posting text before NLP: HTML/URL/email/phone removal, Unicode and whitespace normalization, boilerplate handling, deduplication, location normalization. Use whenever text is loaded, cleaned or shown."
user-invocable: false
metadata:
  roster-id: S4
  owner: data-engineer
---

# Text cleaning and normalization (S4)

**Owner:** `data-engineer` · **Used by:** `data-engineer`, `nltk-expert`, `spacy-expert`, `pyodide-engineer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- One implementation: `pipeline/text_cleaning.py::clean(text) -> str`, reused by build and (ported) analyzer.
- Steps: strip HTML tags/entities → Unicode NFKC → remove URLs, **emails, phone numbers** → collapse whitespace.
- Keep sentence punctuation (spaCy and NLTK need it). Keep `+`, `#`, `/`, `.` inside tokens (C++, C#, CI/CD, .NET).
- Boilerplate (EEO, benefits legalese) stays in text but is filtered from counts by NLTK filters.
- Deduplicate postings on `(title, description)`.
- Normalize locations: "New York, NY", "United States", "Remote".
- Never write raw personal data to `site/` or logs.
- References: `knowledge/data-engineer/cleaning-and-privacy.md`.
