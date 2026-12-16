#!/usr/bin/env node
'use strict';
// my-sugar: official CLI for the My Sugar read-only public API (no key).
const { createClient } = require('../index.js');

const HELP = `my-sugar  Official CLI for the My Sugar (my-sugar.co.il) public API. Read-only, no key.

Usage: my-sugar <command> [args] [--sandbox] [--json]

Commands
  plans                     Premium plans and credit packs (live prices, ILS)
  join                      How to join (steps, free sign-up)
  site                      Site facts and main links
  articles [--q text] [--category id] [--limit n] [--cursor c]
                            List or search guides
  article <id>              Read one guide (Markdown)
  categories                Guide categories
  faqs [--q text]           Frequently asked questions
  ask "<question>" [--summarize] [--limit n]
                            Ask in Hebrew or English (NLWeb)
  mcp                       Print the MCP server URLs and a client config

Options
  --sandbox   Use the fixed test data at https://my-sugar.co.il/sandbox
  --json      Print raw JSON
  --help      Show this help

Docs: https://my-sugar.co.il/api`;

function parse(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const k = a.slice(2);
      if (['sandbox', 'json', 'help', 'summarize'].includes(k)) out[k] = true;
      else out[k] = argv[++i];
    } else out._.push(a);
  }
  return out;
}

function print(data, asJson, fmt) {
  if (!asJson && data && data.data !== undefined) {
    const next = data.next_cursor || (data.meta && data.meta.next_cursor) || (data.pagination && data.pagination.next_cursor);
    data = Array.isArray(data.data) ? { items: data.data, next_cursor: next } : data.data;
  }
  if (asJson || !fmt) { process.stdout.write(JSON.stringify(data, null, 2) + '\n'); return; }
  process.stdout.write(fmt(data) + '\n');
}

const fmtPlans = (d) => {
  const lines = [];
  for (const p of d.premium_plans || []) lines.push(`${p.name_en || p.name}: ${p.price} ${p.currency || d.currency}`);
  for (const c of d.credit_packages || d.credit_packs || []) lines.push(`${c.credits} credits: ${c.price} ${c.currency || d.currency}`);
  return lines.join('\n') || JSON.stringify(d, null, 2);
};
const fmtList = (d) => (Array.isArray(d) ? d : (d.items || d.articles || d.faqs || d.categories || Object.values(d).find(Array.isArray) || [])).map((x) => `${x.id}\t${x.title || x.question || x.name}${x.url ? '\t' + x.url : ''}`).join('\n') + (d.next_cursor ? `\n(next: --cursor ${d.next_cursor})` : '');

async function main() {
  const a = parse(process.argv.slice(2));
  const cmd = a._[0];
  if (!cmd || a.help) { console.log(HELP); return; }
  const c = createClient({ sandbox: !!a.sandbox, userAgent: 'my-sugar-cli/1.1.0' });
  switch (cmd) {
    case 'plans': return print(await c.getPlans(), a.json, fmtPlans);
    case 'join': return print(await c.getJoinSteps(), a.json, (d) => [d.title].concat((d.steps || []).map((st, i) => `${i + 1}. ${typeof st === 'string' ? st : (st.title || st.name || '') + (st.text || st.description ? ': ' + (st.text || st.description) : '')}`)).concat(d.register_url ? [d.register_url] : []).join('\n'));
    case 'site': return print(await c.getSiteInfo(), a.json);
    case 'articles': return print(await c.listArticles({ q: a.q, category: a.category, limit: a.limit, cursor: a.cursor }), a.json, fmtList);
    case 'article': {
      if (!a._[1]) throw new Error('usage: my-sugar article <id>');
      const d = await c.getArticle(a._[1]);
      return print(d, a.json, (x) => (x.title ? '# ' + x.title + '\n\n' : '') + (x.markdown || x.content_markdown || x.body_markdown || x.content || JSON.stringify(x, null, 2)));
    }
    case 'categories': return print(await c.listCategories(), a.json, fmtList);
    case 'faqs': return print(await c.listFaqs({ q: a.q }), a.json, fmtList);
    case 'ask': {
      const q = a._.slice(1).join(' ');
      if (!q) throw new Error('usage: my-sugar ask "<question>"');
      const d = await c.ask(q, { limit: a.limit ? Number(a.limit) : undefined, summarize: !!a.summarize });
      return print(d, a.json, (x) => (x.results || []).map((r) => `${r.name || r.title}\n  ${r.url}`).join('\n') || JSON.stringify(x, null, 2));
    }
    case 'mcp':
      return print({
        product: 'https://my-sugar.co.il/mcp',
        docs: 'https://my-sugar.co.il/mcp/docs',
        sandbox: 'https://my-sugar.co.il/sandbox/mcp',
        stdio: { command: 'npx', args: ['-y', 'my-sugar-mcp'] },
      }, true);
    default:
      console.error(`Unknown command: ${cmd}\n`);
      console.error(HELP);
      process.exitCode = 2;
  }
}

main().catch((e) => { console.error('Error: ' + e.message); process.exitCode = 1; });
