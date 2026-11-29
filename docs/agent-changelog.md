# Agent changelog

Owned by `meta-agent`. Log every change to `.claude/agents/`, `.claude/skills/`
or `knowledge/`.

| Date | Change | Why |
|---|---|---|
| 2026-11-29 | Created 14 subagents, 19 skills and 14 knowledge folders from `docs/expert-roster.md` | Initial team build |
| 2026-11-29 | Added `knowledge/nltk-expert/pyodide-notes.md`; split spaCy `entities-noun-chunks-deps.md` into `named-entities.md`, `noun-chunks.md`, `dependency-parse.md` | NLTK-in-browser guidance for the nltk-expert; focused spaCy notes with verified job-posting examples |
| 2026-11-29 | Consistency pass: nltk 3.9.4 pin, vendored `nltk_data/`, collocation recipe fix in docs/knowledge/skills, `datum` lemma fix, data-contract bigram shape `{a,b}`, test-plan regressions, root `requirements.txt`/`.gitignore`/README | Remove contradictions and latent bugs before the build phase |
