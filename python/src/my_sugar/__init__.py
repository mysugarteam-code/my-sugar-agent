"""Official Python SDK for the My Sugar (my-sugar.co.il) read-only public API.

No API key. Public content only: prices, plans, join steps, guides, FAQ.
Docs: https://my-sugar.co.il/api   OpenAPI: https://my-sugar.co.il/openapi.json
"""
import json
import urllib.error
import urllib.parse
import urllib.request

__version__ = "1.1.1"
__all__ = ["Client", "MySugarError", "PRODUCTION", "SANDBOX", "__version__"]

PRODUCTION = "https://my-sugar.co.il"
SANDBOX = "https://my-sugar.co.il/sandbox"
_V1 = "/agent-api/v1"


class MySugarError(Exception):
    """An API error. ``problem`` holds the RFC 9457 problem details when the server sent them."""

    def __init__(self, status, problem=None):
        problem = problem or {}
        super().__init__(problem.get("detail") or problem.get("title") or "HTTP %s" % status)
        self.status = status
        self.code = problem.get("code")
        self.problem = problem


class Client:
    def __init__(self, sandbox=False, base_url=None, user_agent=None, timeout=20):
        self.base_url = (base_url or (SANDBOX if sandbox else PRODUCTION)).rstrip("/")
        self.user_agent = user_agent or "my-sugar-python/" + __version__
        self.timeout = timeout

    def _request(self, method, path, query=None, body=None, headers=None):
        url = self.base_url + path
        if query:
            q = {k: v for k, v in query.items() if v not in (None, "")}
            if q:
                url += "?" + urllib.parse.urlencode(q)
        h = {"Accept": "application/json", "User-Agent": self.user_agent}
        h.update(headers or {})
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            h["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as res:
                text = res.read().decode("utf-8")
                return json.loads(text) if text else None
        except urllib.error.HTTPError as e:
            text = e.read().decode("utf-8", "replace")
            try:
                problem = json.loads(text)
            except ValueError:
                problem = {"detail": text[:300]}
            raise MySugarError(e.code, problem if isinstance(problem, dict) else {}) from None

    def index(self):
        return self._request("GET", _V1)

    def get_site_info(self):
        return self._request("GET", _V1 + "/site")

    def get_plans(self):
        return self._request("GET", _V1 + "/plans")

    def get_join_steps(self):
        return self._request("GET", _V1 + "/join-steps")

    def list_articles(self, q=None, category=None, limit=None, cursor=None):
        return self._request("GET", _V1 + "/articles", {"q": q, "category": category, "limit": limit, "cursor": cursor})

    def get_article(self, article_id):
        aid = str(article_id)
        if aid.startswith("article:"):
            aid = aid[len("article:"):]
        return self._request("GET", _V1 + "/articles/" + urllib.parse.quote(aid))

    def list_categories(self):
        return self._request("GET", _V1 + "/categories")

    def list_faqs(self, q=None):
        return self._request("GET", _V1 + "/faqs", {"q": q})

    def ask(self, query, limit=None, summarize=False, idempotency_key=None):
        prefer = {"mode": "list, summarize" if summarize else "list"}
        if limit:
            prefer["limit"] = int(limit)
        body = {"query": {"text": str(query)}, "prefer": prefer, "meta": {"version": "0.55"}}
        headers = {"Idempotency-Key": idempotency_key} if idempotency_key else None
        return self._request("POST", "/ask", body=body, headers=headers)
