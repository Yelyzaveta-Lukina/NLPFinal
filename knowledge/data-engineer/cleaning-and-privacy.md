# Cleaning and privacy rules

Project rules (from `docs/04-dataset.md`; nothing here is from an external doc).

1. Strip HTML tags and entities; normalize whitespace; Unicode NFKC.
2. Remove URLs and **email addresses / phone numbers** (regex) before anything
   is written to `site/`. Deploy logs and JSON are public.
3. Drop rows without `title` or `description`; keep 300–15,000 chars.
4. Deduplicate on `(title, description)` — the same posting is often listed in
   many cities.
5. Keep EEO/legal paragraphs in the text but give the NLTK expert the common
   phrases so they can be filtered from counts.
6. Normalize `location` strings ("New York, NY", "United States", "Remote").
7. Fixed seed (42); record row counts before and after each step in `data/README.md`.
