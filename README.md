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

[![skills.sh](https://skills.sh/b/matheusbuniotto/skills)](https://skills.sh/matheusbuniotto/skills)
