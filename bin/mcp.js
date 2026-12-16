#!/usr/bin/env node
'use strict';
// my-sugar-mcp: stdio MCP server that relays JSON-RPC to the official
// My Sugar remote MCP server (Streamable HTTP). Read-only, no key.
//   npx -y my-sugar-mcp            product server (prices, plans, join steps, ask)
//   npx -y my-sugar-mcp --docs     docs server (search_docs, fetch_doc)
//   npx -y my-sugar-mcp --sandbox  fixed test data
const readline = require('readline');

const args = process.argv.slice(2);
const root = args.includes('--sandbox') ? 'https://my-sugar.co.il/sandbox/mcp' : 'https://my-sugar.co.il/mcp';
const url = process.env.MY_SUGAR_MCP_URL || (args.includes('--docs') ? root + '/docs' : root);
let protocolVersion = null;

function send(obj) { process.stdout.write(JSON.stringify(obj) + '\n'); }

async function relay(msg) {
  const headers = { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream', 'User-Agent': 'my-sugar-mcp/1.1.0' };
  if (protocolVersion) headers['MCP-Protocol-Version'] = protocolVersion;
  const res = await fetch(url, { method: 'POST', headers, body: JSON.stringify(msg) });
  if (res.status === 202 || res.status === 204) return;
  const type = res.headers.get('content-type') || '';
  const text = await res.text();
  if (type.includes('text/event-stream')) {
    for (const line of text.split(/\r?\n/)) if (line.startsWith('data:')) { const d = line.slice(5).trim(); if (d) send(JSON.parse(d)); }
    return;
  }
  if (!text) return;
  const data = JSON.parse(text);
  if (msg.method === 'initialize' && data.result && data.result.protocolVersion) protocolVersion = data.result.protocolVersion;
  send(data);
}

const rl = readline.createInterface({ input: process.stdin });
let chain = Promise.resolve();
rl.on('line', (line) => { chain = chain.then(() => handle(line)); });

async function handle(line) {
  line = line.trim();
  if (!line) return;
  let msg;
  try { msg = JSON.parse(line); } catch (e) { send({ jsonrpc: '2.0', id: null, error: { code: -32700, message: 'Parse error' } }); return; }
  try { await relay(msg); }
  catch (e) {
    if (msg && msg.id !== undefined && msg.id !== null) send({ jsonrpc: '2.0', id: msg.id, error: { code: -32603, message: 'Upstream error: ' + e.message } });
  }
}
