# my-sugar (Python)

Official CLI, Python SDK and stdio MCP bridge for **My Sugar** (https://my-sugar.co.il), the Israeli Hebrew-language sugar dating site.
Uses the public, read-only, keyless API. No member data is reachable through it. No dependencies, Python 3.8+.

## CLI

```bash
pip install my-sugar
my-sugar plans
my-sugar join
my-sugar articles --q "בטיחות" --limit 5
my-sugar article 51
my-sugar ask "כמה עולה מנוי פרימיום?"
my-sugar plans --sandbox --json
```

Or without installing: `pipx run my-sugar plans` / `uvx my-sugar plans`.

## SDK

```python
from my_sugar import Client, MySugarError

client = Client()                 # Client(sandbox=True) for fixed test data
plans = client.get_plans()
answer = client.ask("how do I join?", idempotency_key="req-123")
```

Methods: `index`, `get_site_info`, `get_plans`, `get_join_steps`, `list_articles`, `get_article`, `list_categories`, `list_faqs`, `ask`. Errors raise `MySugarError` with `status` and `code` (RFC 9457).

## MCP

Remote (preferred, Streamable HTTP, no auth): `https://my-sugar.co.il/mcp` (product) and `https://my-sugar.co.il/mcp/docs` (docs).

Local stdio bridge for clients that only speak stdio:

```json
{ "mcpServers": { "my-sugar": { "command": "uvx", "args": ["--from", "my-sugar", "my-sugar-mcp"] } } }
```

Add `"--docs"` for the docs server or `"--sandbox"` for test data.

## Links

- API docs: https://my-sugar.co.il/api
- OpenAPI: https://my-sugar.co.il/openapi.json
- Agent kit (JS CLI/SDK, skills, agent rules): https://github.com/mysugarteam-code/my-sugar-agent

MIT licensed.
