# CLAUDE.md and rules

Source: https://code.claude.com/docs/en/memory

- Project memory: `./CLAUDE.md` or `./.claude/CLAUDE.md`; loaded from the
  working directory and every directory above it. Subdirectory CLAUDE.md files
  load on demand when files there are touched.
- `@path/to/file` imports other files (relative to the importing file, max 4 hops).
- `.claude/rules/*.md` with `paths:` frontmatter → instructions only for
  matching files.
- Keep each CLAUDE.md **under ~200 lines**; long files reduce adherence.
- Subagents receive CLAUDE.md (unless `omitClaudeMd: true`) but not the main
  conversation's auto memory.
