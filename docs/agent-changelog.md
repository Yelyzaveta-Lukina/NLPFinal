# Agent changelog

Owned by `meta-agent`. Log every change to `.claude/agents/`, `.claude/skills/`
or `knowledge/`.

| Date | Change | Why |
|---|---|---|
| 2026-11-29 | Created 14 subagents, 19 skills and 14 knowledge folders from `docs/expert-roster.md` | Initial team build |
| 2026-11-29 | Added `knowledge/nltk-expert/pyodide-notes.md`; split spaCy `entities-noun-chunks-deps.md` into `named-entities.md`, `noun-chunks.md`, `dependency-parse.md` | NLTK-in-browser guidance for the nltk-expert; focused spaCy notes with verified job-posting examples |
| 2026-11-29 | Consistency pass: nltk 3.9.4 pin, vendored `nltk_data/`, collocation recipe fix in docs/knowledge/skills, `datum` lemma fix, data-contract bigram shape `{a,b}`, test-plan regressions, root `requirements.txt`/`.gitignore`/README | Remove contradictions and latent bugs before the build phase |
| 2026-11-29 | No agent/skill files changed. Flagged for meta-agent: (1) knowledge notes recommend `nltk.data.path.insert(0, ...)`, which lets a stray `~/nltk_data` win — project now replaces the path (decisions.md); (2) the Agent tool was not available to the orchestrator session, so it did every expert's work itself following their agent files | Build phase retro input |
| 2026-11-30 | Knowledge/skill notes: `nltk.data.path[:] = [...]` instead of `insert(0, ...)`; taxonomy note on `title_only.jsonl` and real-data curation rules | The build found that an `insert(0)` lets a stray `~/nltk_data` win over the vendored zips; new pattern file needed documenting |
