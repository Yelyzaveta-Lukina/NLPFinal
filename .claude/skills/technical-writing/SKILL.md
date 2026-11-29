---
name: technical-writing
description: "Writing rules for docs, READMEs, knowledge notes, UI help and the final report: Google developer style (second person, active voice, sentence-case headings, code font), sourced claims with links, numbers from generated data, TASL attribution. Use whenever writing prose for humans or agents."
user-invocable: false
metadata:
  roster-id: S16
  owner: technical-writer
---

# Technical writing (S16)

**Owner:** `technical-writer` · **Used by:** `orchestrator`, `meta-agent`, `ux-designer`, `eval-analyst`, `technical-writer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Second person, active voice, present tense; sentence-case headings; serial commas.
- `Code font` for code, paths, commands; **bold** for UI elements; descriptive link text.
- Every claim about a tool links its official docs; mark unsourced items "project rule" or "verified locally".
- Numbers come from generated files (`site/data/*.json`), never retyped.
- Attribution uses TASL: Title, Author, Source, License (+ what changed).
- Knowledge notes: short, factual, with the source URL at the top.
- References: `knowledge/technical-writer/`.
