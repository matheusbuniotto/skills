---
name: n8n-to-skill
description: Convert an n8n workflow (exported JSON, workflow ID, or one visible via an n8n MCP server) into a native Claude Code / Claude Desktop / claude.ai agent skill conforming to the Agent Skills spec. Use when the user wants an n8n workflow or automation turned into, replaced by, or migrated to a Claude skill.
---

# n8n → Skill

Converts one n8n workflow into one skill. Two output shapes exist —
**Direction A** (thin caller: the skill just invokes the still-running
workflow's webhook/MCP endpoint) and **Direction B** (pure skill: the graph
is reproduced as steps the agent executes itself). Most real workflows are a
mix; decide per node, not just once for the whole workflow.

## 1. Get the workflow JSON

Same MCP-first rule as everywhere else in this skill: if an n8n MCP server
is already available in this session (tool names like `mcp__n8n__*`, e.g.
`list_workflows` / `get_workflow`), use it to fetch the workflow by name or
ID — that's the live source of truth and skips exporting a file by hand. If
no n8n MCP tool is available, ask the user for one of: an exported file,
`n8n export:workflow --id=<id> --output=workflow.json`, `GET
/api/v1/workflows/{id}` (header `X-N8N-API-KEY`), or the editor's Download.
Done when you have JSON with a top-level `nodes[]` and `connections{}`,
regardless of source.

## 2. Classify every node and linearise the graph

Run `scripts/classify_workflow.py workflow.json`. It tags every node
`TRIGGER` / `LOGIC` / `OPAQUE` / `INTEGRATION` and returns the BFS order from
the trigger plus any branch fan-out (IF/Switch outputs). Don't hand-trace
`connections` yourself — it's keyed by node **name** not `id`, indexed by
output slot, and easy to get subtly wrong by eye.

Rules the script applies:
- **TRIGGER** — type ends in `Trigger`, is `webhook`/`manualTrigger`/
  `chatTrigger`/`mcpTrigger`/`scheduleTrigger`, or the node's `group`
  includes `trigger`/`schedule`.
- **LOGIC** — `set`, `if`, `switch`, `merge`, `filter`, `sort`, `aggregate`,
  `itemLists`, `dateTime`, `html`, `htmlExtract`, `markdown`, `crypto`,
  `noOp`, `compareDatasets`, `splitInBatches` — pure data-shape/branch
  nodes, no external calls.
- **OPAQUE** — `code`, `function`, `functionItem`, `executeCommand`.
- **INTEGRATION** — everything else: a named third-party service node
  (`slack`, `github`, `airtable`, `googleDrive`, a bare `httpRequest` node
  whose URL/credential points at a known service, …).

Done when every node in `nodes[]` has exactly one tag and `unreached` is
empty (or the leftover nodes are genuinely dead in the original workflow).

## 3. For each INTEGRATION node, check MCP before anything else

Hard rule: never emit a raw HTTP call or a credentialed script for an
integration node until an MCP server for that service has been ruled out.

1. Look it up in `references/mcp-catalog.md`.
2. Not listed → check this session's own available MCP tools (names like
   `mcp__<connector>__*`) and do one web search ("`<service>` MCP server")
   before concluding none exists.
3. Found one → emit a step: "Use the `<tool>` MCP tool to `<action>`."
   Credentials live in the MCP connector; the skill never sees them.
4. Genuinely no MCP → fall back, in this order:
   - **Direction A** — thin caller hitting the workflow's own
     webhook / MCP-Server-Trigger, if the n8n instance keeps running.
   - **Direction B raw HTTP** — emit the documented API call as a
     `scripts/` caller; name the exact env var the agent must set for the
     credential, never inline a secret.

## 4. Write one step per node, in the script's `order`

- **LOGIC** → describe the transform or branch in prose; agents reshape
  data natively, don't write code for a one-line description.
- **Branch node** (IF/Switch, per `branches` in the script output) → a
  skill branch, each with its own completion criterion.
- **INTEGRATION** → the MCP step (or fallback) from §3.
- **OPAQUE** → if the Code node's logic is simple, describe its intent as a
  step; if it's genuinely complex, ship it verbatim as a `scripts/` file
  the skill calls, don't try to re-derive it in prose.
- **Loop / `splitInBatches`** → describe as "for each item…"; if the batch
  count is unbounded, say so instead of unrolling it — that will blow the
  context budget.

## 5. Emit the skill folder

```
<workflow-name>/
├── SKILL.md              # steps above, ≤500 lines / 5000 tokens
├── scripts/              # only the fallback callers from §3.4 / opaque code from §4
└── references/
    └── workflow.json     # the original export, for audit/regeneration
```

Frontmatter: `name` kebab-case, matches the directory. `description` states
what it does + "Use when …" triggers pulled from the workflow's own
name/notes, not generic phrasing.

Carry these into the new skill's own **Gotchas** section — they're
easy to silently drop when reproducing a workflow as prose:
- Never inline credentials — name the env var/credential the agent must
  resolve.
- `={{ ... }}` parameter values are n8n expressions, not literals — resolve
  them statically or hand them to the agent as a template.
- Polling/schedule triggers have no skill equivalent — document them as
  "runs in n8n" and expose only the on-demand path as the skill.
- `continueOnFail`/error-branch behavior doesn't carry over automatically —
  say explicitly whether a failed step should be swallowed or surfaced.

## 6. Validate

Check: `name` matches the directory and is kebab-case; `description`
includes triggers; body is under the size budget. Run `npx skills-ref
validate ./<new-skill>` if available, otherwise verify these by hand.
