# Choosing models

Source: https://code.claude.com/docs/en/sub-agents#choose-a-model

- `model:` accepts `sonnet`, `opus`, `haiku`, `fable`, a full model ID, or `inherit`.
- Precedence: per-invocation parameter > frontmatter `model` >
  `CLAUDE_CODE_SUBAGENT_MODEL` > parent's model.
- `CLAUDE_CODE_SUBAGENT_MODEL` + `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` forces one
  model on every subagent (overrides our choices — don't set it in this repo).
- Docs: route tasks to "faster, lower-cost models like Haiku" to control cost.

Team rule of thumb:
- **opus** — open-ended judgment, cross-cutting decisions, subtle NLP
  correctness (orchestrator, meta-agent, spacy-expert, nltk-expert).
- **sonnet** — well-scoped engineering and writing (most builders).
- **haiku** — high-volume, mechanical, checkable work (taxonomy alias expansion).
