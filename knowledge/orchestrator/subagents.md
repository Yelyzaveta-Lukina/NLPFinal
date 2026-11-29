# Claude Code subagents — what the orchestrator needs to know

Source: https://code.claude.com/docs/en/sub-agents

- A subagent runs in **its own context window** with its own system prompt,
  tools and permissions, and returns only a summary. Claude delegates based on
  each subagent's `description`.
- Project subagents live in `.claude/agents/*.md` (YAML frontmatter + system
  prompt). Only `name` and `description` are required.
- A subagent starts **fresh**: it does not see the main conversation, files
  already read, or invoked skills. It gets its system prompt, the **task
  message you write**, CLAUDE.md files, git status, and its preloaded `skills`.
  → Every delegation message must be self-contained: goal, inputs (paths),
  expected output, done criteria.
- `skills:` in frontmatter injects full skill content at startup.
- `model:` can be `sonnet`, `opus`, `haiku`, `fable`, a full ID, or `inherit`.
  Order: per-invocation model > frontmatter `model` > `CLAUDE_CODE_SUBAGENT_MODEL` > parent.
- Custom subagents spawned from the main conversation start **in the
  background** by default; run them in parallel when tasks are independent,
  chain them when one needs another's output.
- Subagents can't use `AskUserQuestion`; questions for the human come back to you.
- Keep descriptions short: combined descriptions over 15,000 tokens trigger a warning.
