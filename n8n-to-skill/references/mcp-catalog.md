# Known MCP servers, by n8n integration node

Starting point, not exhaustive — the MCP ecosystem moves fast. If a service
isn't here: (1) check this session's own available MCP tools for a name like
`mcp__<connector>__*` matching the service, (2) web-search "`<service>` MCP
server", (3) only then fall back to raw HTTP/API-key.

| n8n node type (short) | Service | Known MCP | Notes |
|---|---|---|---|
| `gmail` | Gmail | Google Workspace MCP (Gmail connector) | search/label/draft — sending still goes through the user's own account |
| `googleCalendar` | Google Calendar | Google Workspace MCP (Calendar connector) | |
| `googleDrive` | Google Drive | Google Workspace MCP (Drive connector) | read/search/metadata; check write support before assuming |
| `jira` / `confluence` | Atlassian | Atlassian Rovo MCP | needs an auth step (`authenticate` / `complete_authentication` tools) |
| `linear` | Linear | Linear MCP | also needs an auth step |
| `raindrop` | Raindrop | Raindrop MCP | |
| `github` | GitHub | Official GitHub MCP server (`github/github-mcp-server`) | repos/issues/PRs/actions |
| `slack` | Slack | Official Slack MCP server | |
| `notion` | Notion | Official Notion MCP server | |
| `postgres` / `mySql` | Postgres/MySQL | MCP reference DB servers (`modelcontextprotocol/servers`) | read-only by default in the reference impl — check before assuming writes work |
| `awsS3` / other AWS nodes | AWS | Provider-specific MCP servers exist for several AWS services | verify per-service, AWS's MCP coverage is uneven |
| anything Zapier already connects | (thousands of apps) | Zapier MCP | broad middle rung — try this before writing a custom HTTP caller for a long-tail SaaS app |

If none of the above applies and no live check turns one up, fall back per
`SKILL.md`'s Direction A/B rules — never skip straight to embedding a raw API
key in the generated skill.
