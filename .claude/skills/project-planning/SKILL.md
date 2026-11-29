---
name: project-planning
description: "How work is planned and coordinated: phases and exit criteria, task decomposition by owner, self-contained delegation messages, dependency ordering and parallelism, decision log, risk tracking. Use when planning, delegating or resolving disagreements."
user-invocable: false
metadata:
  roster-id: S17
  owner: orchestrator
---

# Project planning and coordination (S17)

**Owner:** `orchestrator` · **Used by:** `orchestrator`, `meta-agent`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Phases: Design → Build (data/NLP, site/browser) → Test & evaluate → Deploy → Document; meta-agent retro after each.
- Each task has: owner agent, inputs (paths), output (paths), done criteria, reviewer.
- Delegation messages are self-contained (subagents start with fresh context): goal, files, constraints, expected report.
- Run independent tasks in parallel; chain dependent ones (data → NLP → pipeline → frontend → tests → deploy).
- Decisions and trade-offs go to `docs/decisions.md` (date, decision, why, owner).
- Escalate to the human lead: scope changes, new dependencies, anything off-Netlify, merges to main.
- References: `knowledge/orchestrator/phase-plan.md`.
