# Skill files

Source: https://code.claude.com/docs/en/skills

- Project skills: `.claude/skills/<skill-name>/SKILL.md`; the directory name
  (or `name`) becomes `/skill-name`. Commit them.
- Frontmatter (all optional; `description` recommended): `name`,
  `description`, `when_to_use`, `argument-hint`, `arguments`,
  `disable-model-invocation`, `user-invocable`, `allowed-tools`,
  `disallowed-tools`, `model`, `effort`, `context: fork`, `agent`, `paths`,
  `hooks`, `shell`, `metadata`, `license`, `compatibility`.
- `description` + `when_to_use` are truncated at **1,536 characters** — put
  the key use case first.
- `user-invocable: false` → only Claude loads it (background knowledge, hidden
  from the `/` menu). `disable-model-invocation: true` → only the user can run it.
- Supporting files next to `SKILL.md` load only when referenced; keep
  `SKILL.md` **under 500 lines**.
- Content stays in context once loaded → write standing instructions, concisely.
