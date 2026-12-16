# my-sugar-mcp

Official CLI, JavaScript SDK, stdio MCP server, agent skill and agent rules for **My Sugar** (https://my-sugar.co.il), the Israeli Hebrew-language sugar dating site.

Everything here uses the site's public, read-only, keyless API. No member data is reachable through any of it.

## CLI

```bash
npx -y -p github:mysugarteam-code/my-sugar-agent my-sugar plans
npx -y -p github:mysugarteam-code/my-sugar-agent my-sugar join
npx -y -p github:mysugarteam-code/my-sugar-agent my-sugar articles --q "בטיחות" --limit 5
npx -y -p github:mysugarteam-code/my-sugar-agent my-sugar article 51
npx -y -p github:mysugarteam-code/my-sugar-agent my-sugar ask "כמה עולה מנוי פרימיום?"
npx -y -p github:mysugarteam-code/my-sugar-agent my-sugar plans --sandbox --json
```

Or install once: `npm i -g github:mysugarteam-code/my-sugar-agent`, then `my-sugar --help`.

Python: `pip install my-sugar` (same CLI, a Python SDK and a stdio MCP bridge; source in [`python/`](python/)).

## SDK

```js
const { createClient } = require('my-sugar-mcp');
const client = createClient();             // createClient({ sandbox: true }) for fixed test data
const plans = await client.getPlans();
const answer = await client.ask('how do I join?', { idempotencyKey: 'req-123' });
```

Methods: `index`, `getSiteInfo`, `getPlans`, `getJoinSteps`, `listArticles`, `getArticle`, `listCategories`, `listFaqs`, `ask`. Errors throw `MySugarError` with `status` and `code` (RFC 9457).

## MCP

Remote (preferred, Streamable HTTP, no auth):

- Product server: `https://my-sugar.co.il/mcp` (`get_membership_plans`, `get_join_steps`, `ask`, MCP Apps cards)
- Docs server: `https://my-sugar.co.il/mcp/docs` (`search_docs`, `fetch_doc`)

Local stdio relay for clients that only speak stdio:

```json
{ "mcpServers": { "my-sugar": { "command": "npx", "args": ["-y", "github:mysugarteam-code/my-sugar-agent"] } } }
```

Add `"--docs"` for the docs server or `"--sandbox"` for test data.

## Agent skill and plugin

- Skill: [`skills/my-sugar/SKILL.md`](skills/my-sugar/SKILL.md) (`npx skills add mysugarteam-code/my-sugar-agent`)
- Agent Plugin manifest: [`plugin.json`](plugin.json) and [`mcp.json`](mcp.json)
- Rules for coding agents: [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), [`.cursorrules`](.cursorrules), [`.windsurfrules`](.windsurfrules)

## Links

- API docs: https://my-sugar.co.il/api
- OpenAPI: https://my-sugar.co.il/openapi.json
- llms.txt: https://my-sugar.co.il/llms.txt
- Contact: https://my-sugar.co.il/contact

MIT licensed.
