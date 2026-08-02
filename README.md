# skills

Agent skills for Claude Code, Claude Desktop, and claude.ai, built to the
[Agent Skills spec](https://agentskills.io/specification).

## n8n-to-skill

Converts an n8n workflow (exported JSON, workflow ID, or one visible via an
n8n MCP server) into a native Claude skill — preferring an MCP server for
any third-party integration node (Slack, GitHub, Google Drive, ...) before
falling back to a raw HTTP call.

Use this skill when you have an n8n workflow or automation you want turned
into, replaced by, or migrated to a Claude skill.

```bash
npx skills add matheusbuniotto/skills --skill n8n-to-skill
```

See [`n8n-to-skill/SKILL.md`](n8n-to-skill/SKILL.md) for the full process.

## codebase-health

Audits a codebase, module, or diff against the eight habits senior engineers
use to keep codebases healthy — removing ambiguity, turning assumptions into
executable evidence, clarifying ownership, reducing invalid states, making
failures investigable, questioning abstractions, deleting temporary decisions,
and optimizing for the next change.

Use this skill when you want a codebase/module health audit, a maintainability
review of a PR or diff, or help simplifying/clarifying code.

```bash
npx skills add <owner>/ai-github --skill codebase-health
```

See [`codebase-health/SKILL.md`](codebase-health/SKILL.md) for the two
workflows (health audit and diff review).

[![skills.sh](https://skills.sh/b/matheusbuniotto/skills)](https://skills.sh/matheusbuniotto/skills)
