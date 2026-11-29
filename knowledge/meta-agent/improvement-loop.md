# Improving the team (project process)

1. After each phase, read the agents' outputs and failures.
2. Classify each problem: missing knowledge → add a note to
   `knowledge/<agent>/` with a source link; unclear instructions → edit the
   agent prompt; repeated cross-agent rule → edit a shared skill; wrong model
   → change `model:` and record why in `docs/agent-brains.md`.
3. Keep knowledge notes factual and sourced; mark anything not from an
   official page as "project rule" or "verified locally".
4. Re-check after edits: every agent file has `name`, `description`,
   `model`, `skills` that exist; every skill folder has `SKILL.md`.
5. Log changes in `docs/agent-changelog.md`.
