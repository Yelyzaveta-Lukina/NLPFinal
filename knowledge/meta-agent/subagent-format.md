# Subagent files

Source: https://code.claude.com/docs/en/sub-agents

```markdown
---
name: code-reviewer
description: Reviews code for quality and best practices
tools: Read, Glob, Grep
model: sonnet
---

You are a code reviewer. When invoked, analyze the code and provide
specific, actionable feedback on quality, security, and best practices.
```

- Location: `.claude/agents/` (project, check into git; scanned recursively;
  identity comes only from `name`). Changes are picked up within seconds.
- **Required**: `name` (no `:`, ≤ 256 chars, must not start with `-`) and
  `description`. A file without `name` is treated as documentation; without
  `description` it's skipped.
- Optional fields (exact camelCase; unknown fields are silently ignored):
  `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills`,
  `mcpServers`, `hooks`, `memory` (`user`|`project`|`local`), `background`,
  `omitClaudeMd`, `effort`, `isolation: worktree`, `color`, `initialPrompt`.
- `tools` omitted → inherits all tools. To preload skills use `skills:`, not
  `Skill` in `tools`. Up to 32 skills are injected in full at startup.
- Skills with `disable-model-invocation: true` **cannot be preloaded**.
- The body is the whole system prompt (the Claude Code system prompt is not included).
- Keep descriptions short; detail goes in the body.
