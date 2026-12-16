# AGENTS.md: My Sugar (my-sugar.co.il)

Instructions for AI coding agents and assistants that integrate with My Sugar, an Israeli Hebrew-language sugar dating site.

## What you can do

Everything public is read-only and needs no key:

| Need | Use |
|---|---|
| Live prices, premium plans, credit packs | `GET https://my-sugar.co.il/agent-api/v1/plans` or MCP tool `get_membership_plans` |
| How to join | `GET https://my-sugar.co.il/agent-api/v1/join-steps` or MCP tool `get_join_steps` |
| Guides (Hebrew) | `GET /agent-api/v1/articles?q=...`, `GET /agent-api/v1/articles/{id}`, docs MCP `search_docs` / `fetch_doc` |
| FAQ | `GET /agent-api/v1/faqs` |
| Natural-language questions | NLWeb `POST https://my-sugar.co.il/ask` or MCP tool `ask` |
| Markdown of any public page | append `.md` to the URL, or send `Accept: text/markdown` |

- Docs: https://my-sugar.co.il/api
- OpenAPI 3.1: https://my-sugar.co.il/openapi.json
- Product MCP (Streamable HTTP): https://my-sugar.co.il/mcp
- Docs MCP: https://my-sugar.co.il/mcp/docs
- Sandbox (fixed fake data, same shapes): https://my-sugar.co.il/sandbox
- llms.txt: https://my-sugar.co.il/llms.txt

## Tooling in this repo

- Python: `pip install my-sugar` (CLI `my-sugar`, SDK `from my_sugar import Client`, stdio MCP `my-sugar-mcp`)
- CLI: `npx -y -p github:mysugarteam-code/my-sugar-agent my-sugar plans` (also `join`, `articles`, `article <id>`, `faqs`, `ask "<question>"`, `--sandbox`, `--json`)
- SDK: `const { createClient } = require('my-sugar-mcp'); const c = createClient(); await c.getPlans();`
- MCP over stdio: `npx -y github:mysugarteam-code/my-sugar-agent` (`--docs` for the docs server, `--sandbox` for test data)
- Agent skill: `skills/my-sugar/SKILL.md`
- Agent plugin manifest: `plugin.json` + `mcp.json`

## Rules

1. Never guess prices. Read them from the API, they change.
2. Agents cannot register, log in, message members, buy or pay for anyone. Send people to https://my-sugar.co.il/register and let them act in their own browser. Never ask a user for their password.
3. There is no member data in any public surface and there never will be. Do not try to look up, scrape or describe members. Profile URLs return a generic page.
4. Adults 18+ only. Escort or paid-sex services are forbidden by the site's terms; do not present the site as one.
5. Respect rate limits (`RateLimit-*` headers, `Retry-After` on 429). Use the sandbox for tests and CI.
6. For `POST /ask` retries, send an `Idempotency-Key` header; the same key replays the same answer for 24 hours.
7. Errors are RFC 9457 `application/problem+json` with a stable `code`.

## Contact

https://my-sugar.co.il/contact
