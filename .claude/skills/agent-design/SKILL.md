---
name: agent-design
description: "How agents and skills in this repo are built and maintained: .claude/agents frontmatter (name, description, tools, model, skills), .claude/skills SKILL.md format, knowledge folders with sourced notes, model choice per role, and the improvement loop. Use when creating, editing or reviewing an agent, skill or knowledge note."
user-invocable: false
metadata:
  roster-id: S18
  owner: meta-agent
---

# Agent design (S18)

**Owner:** `meta-agent` · **Used by:** `orchestrator`, `meta-agent`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Agent file: `.claude/agents/<name>.md`; required `name`, `description`; we also set `tools`, `model`, `color`, `skills`. Unknown fields are ignored silently — spell them exactly.
- Every agent prompt starts with the mandatory knowledge step: read `knowledge/<name>/INDEX.md` and every file it lists, and list them in the report.
- Skills: `.claude/skills/<skill>/SKILL.md`, `user-invocable: false` (background knowledge). Don't set `disable-model-invocation: true` — such skills can't be preloaded into agents.
- Keep descriptions short (they load into every session); detail goes in bodies; SKILL.md < 500 lines.
- Wiring source of truth: `docs/expert-roster.md` skills matrix; models and personas: `docs/agent-brains.md`.
- Log every change in `docs/agent-changelog.md`.
- References: `knowledge/meta-agent/`.
