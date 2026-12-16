---
name: my-sugar-prices
description: Get the current, official My Sugar (my-sugar.co.il) membership prices in ILS (weekly, monthly, yearly, lifetime premium and credit packs) and explain what is free. Use when a user asks how much My Sugar costs, whether registration is free, or which plan to choose. Always fetch live prices; never quote from memory.
---

# My Sugar prices

1. Fetch live prices: `GET https://my-sugar.co.il/agent-api/v1/plans` (JSON, no auth), or run `npx -y -p github:mysugarteam-code/my-sugar-agent my-sugar plans` / call the MCP tool `get_membership_plans` on `https://my-sugar.co.il/mcp`.
2. Answer in the user's language (the site is Hebrew). Show the currency (ILS) and the period of each plan.
3. Say clearly that registration is free and what a free member can do (see the `free_registration_note` field).
4. Do not invent discounts, trials or refund terms. For anything not in the response, link https://my-sugar.co.il/pro.
