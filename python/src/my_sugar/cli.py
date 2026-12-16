"""my-sugar: official CLI for the My Sugar read-only public API (no key)."""
import argparse
import json
import sys

from . import Client, MySugarError, __version__

EPILOG = "Docs: https://my-sugar.co.il/api"


def _out(text):
    data = (text + "\n").encode("utf-8")
    try:
        sys.stdout.buffer.write(data)
        sys.stdout.flush()
    except AttributeError:
        sys.stdout.write(text + "\n")


def _unwrap(data):
    if isinstance(data, dict) and "data" in data:
        nxt = data.get("next_cursor") or (data.get("meta") or {}).get("next_cursor") or (data.get("pagination") or {}).get("next_cursor")
        if isinstance(data["data"], list):
            return {"items": data["data"], "next_cursor": nxt}
        return data["data"]
    return data


def _fmt_plans(d):
    lines = []
    cur = d.get("currency", "")
    for p in d.get("premium_plans") or []:
        lines.append("%s: %s %s" % (p.get("name_en") or p.get("name"), p.get("price"), p.get("currency") or cur))
    for c in d.get("credit_packages") or d.get("credit_packs") or []:
        lines.append("%s credits: %s %s" % (c.get("credits"), c.get("price"), c.get("currency") or cur))
    return "\n".join(lines) or json.dumps(d, ensure_ascii=False, indent=2)


def _fmt_list(d):
    items = d if isinstance(d, list) else (d.get("items") or next((v for v in d.values() if isinstance(v, list)), []))
    rows = []
    for x in items:
        row = "%s\t%s" % (x.get("id"), x.get("title") or x.get("question") or x.get("name"))
        if x.get("url"):
            row += "\t" + x["url"]
        rows.append(row)
    if isinstance(d, dict) and d.get("next_cursor"):
        rows.append("(next: --cursor %s)" % d["next_cursor"])
    return "\n".join(rows)


def _fmt_join(d):
    lines = [d.get("title") or ""]
    for i, st in enumerate(d.get("steps") or [], 1):
        if isinstance(st, str):
            lines.append("%d. %s" % (i, st))
        else:
            text = st.get("text") or st.get("description")
            lines.append("%d. %s%s" % (i, st.get("title") or st.get("name") or "", (": " + text) if text else ""))
    if d.get("register_url"):
        lines.append(d["register_url"])
    return "\n".join(lines)


def _fmt_article(x):
    head = ("# " + x["title"] + "\n\n") if x.get("title") else ""
    return head + (x.get("markdown") or x.get("content_markdown") or x.get("body_markdown") or x.get("content") or json.dumps(x, ensure_ascii=False, indent=2))


def _fmt_ask(x):
    rows = ["%s\n  %s" % (r.get("name") or r.get("title"), r.get("url")) for r in x.get("results") or []]
    return "\n".join(rows) or json.dumps(x, ensure_ascii=False, indent=2)


def build_parser():
    p = argparse.ArgumentParser(prog="my-sugar", description="Official CLI for the My Sugar (my-sugar.co.il) public API. Read-only, no key.", epilog=EPILOG)
    p.add_argument("--version", action="version", version="my-sugar " + __version__)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--sandbox", action="store_true", help="use the fixed test data at https://my-sugar.co.il/sandbox")
    common.add_argument("--json", action="store_true", help="print raw JSON")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("plans", parents=[common], help="premium plans and credit packs (live prices, ILS)")
    sub.add_parser("join", parents=[common], help="how to join (steps, free sign-up)")
    sub.add_parser("site", parents=[common], help="site facts and main links")
    a = sub.add_parser("articles", parents=[common], help="list or search guides")
    a.add_argument("--q")
    a.add_argument("--category")
    a.add_argument("--limit", type=int)
    a.add_argument("--cursor")
    one = sub.add_parser("article", parents=[common], help="read one guide (Markdown)")
    one.add_argument("id")
    sub.add_parser("categories", parents=[common], help="guide categories")
    f = sub.add_parser("faqs", parents=[common], help="frequently asked questions")
    f.add_argument("--q")
    q = sub.add_parser("ask", parents=[common], help="ask in Hebrew or English (NLWeb)")
    q.add_argument("question", nargs="+")
    q.add_argument("--summarize", action="store_true")
    q.add_argument("--limit", type=int)
    sub.add_parser("mcp", parents=[common], help="print the MCP server URLs and a client config")
    return p


def main(argv=None):
    parser = build_parser()
    a = parser.parse_args(argv)
    if not a.cmd:
        parser.print_help()
        return 0
    c = Client(sandbox=a.sandbox, user_agent="my-sugar-cli-python/" + __version__)
    try:
        if a.cmd == "mcp":
            data, fmt = {
                "product": "https://my-sugar.co.il/mcp",
                "docs": "https://my-sugar.co.il/mcp/docs",
                "sandbox": "https://my-sugar.co.il/sandbox/mcp",
                "stdio": {"command": "uvx", "args": ["--from", "my-sugar", "my-sugar-mcp"]},
            }, None
            a.json = True
        elif a.cmd == "plans":
            data, fmt = c.get_plans(), _fmt_plans
        elif a.cmd == "join":
            data, fmt = c.get_join_steps(), _fmt_join
        elif a.cmd == "site":
            data, fmt = c.get_site_info(), None
        elif a.cmd == "articles":
            data, fmt = c.list_articles(q=a.q, category=a.category, limit=a.limit, cursor=a.cursor), _fmt_list
        elif a.cmd == "article":
            data, fmt = c.get_article(a.id), _fmt_article
        elif a.cmd == "categories":
            data, fmt = c.list_categories(), _fmt_list
        elif a.cmd == "faqs":
            data, fmt = c.list_faqs(q=a.q), _fmt_list
        else:
            data, fmt = c.ask(" ".join(a.question), limit=a.limit, summarize=a.summarize), _fmt_ask
    except MySugarError as e:
        sys.stderr.write("Error: %s\n" % e)
        return 1
    except OSError as e:
        sys.stderr.write("Network error: %s\n" % e)
        return 1
    if a.cmd != "mcp" and not a.json:
        data = _unwrap(data)
    if a.json or fmt is None:
        _out(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        _out(fmt(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
