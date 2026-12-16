'use strict';
// Official JavaScript SDK for the My Sugar read-only public API.
// No API key. Public content only: prices, plans, join steps, guides, FAQ.
// Docs: https://my-sugar.co.il/api  OpenAPI: https://my-sugar.co.il/openapi.json

const PRODUCTION = 'https://my-sugar.co.il';
const SANDBOX = 'https://my-sugar.co.il/sandbox';

class MySugarError extends Error {
  constructor(status, problem) {
    super((problem && (problem.detail || problem.title)) || ('HTTP ' + status));
    this.name = 'MySugarError';
    this.status = status;
    this.code = problem && problem.code;
    this.problem = problem;
  }
}

function createClient(opts) {
  opts = opts || {};
  const base = (opts.baseUrl || (opts.sandbox ? SANDBOX : PRODUCTION)).replace(/\/+$/, '');
  const ua = opts.userAgent || 'my-sugar-sdk/1.1.0';
  const timeoutMs = opts.timeoutMs || 20000;

  async function request(method, path, query, body, extraHeaders) {
    const url = new URL(base + path);
    if (query) for (const [k, v] of Object.entries(query)) if (v !== undefined && v !== null && v !== '') url.searchParams.set(k, String(v));
    const headers = Object.assign({ Accept: 'application/json', 'User-Agent': ua }, extraHeaders || {});
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    const ctrl = new AbortController();
    const t = setTimeout(() => ctrl.abort(), timeoutMs);
    try {
      const res = await fetch(url, { method, headers, body: body === undefined ? undefined : JSON.stringify(body), signal: ctrl.signal });
      const text = await res.text();
      let data;
      try { data = text ? JSON.parse(text) : null; } catch (e) { data = { detail: text.slice(0, 300) }; }
      if (!res.ok) throw new MySugarError(res.status, data);
      return data;
    } finally { clearTimeout(t); }
  }

  const v1 = '/agent-api/v1';
  return {
    baseUrl: base,
    index: () => request('GET', v1),
    getSiteInfo: () => request('GET', v1 + '/site'),
    getPlans: () => request('GET', v1 + '/plans'),
    getJoinSteps: () => request('GET', v1 + '/join-steps'),
    listArticles: (p) => request('GET', v1 + '/articles', p || {}),
    getArticle: (id) => request('GET', v1 + '/articles/' + encodeURIComponent(String(id).replace(/^article:/, ''))),
    listCategories: () => request('GET', v1 + '/categories'),
    listFaqs: (p) => request('GET', v1 + '/faqs', p || {}),
    ask: (query, p) => {
      p = p || {};
      const headers = p.idempotencyKey ? { 'Idempotency-Key': p.idempotencyKey } : undefined;
      const prefer = { mode: p.summarize ? 'list, summarize' : 'list' };
      if (p.limit) prefer.limit = p.limit;
      const body = { query: { text: String(query) }, prefer: prefer, meta: { version: '0.55' } };
      return request('POST', '/ask', undefined, body, headers);
    },
  };
}

module.exports = { createClient, MySugarError, PRODUCTION, SANDBOX };
