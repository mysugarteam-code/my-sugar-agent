"""my-sugar-mcp: stdio MCP server that relays JSON-RPC to the official My Sugar
remote MCP server (Streamable HTTP). Read-only, no key.

    my-sugar-mcp            product server (prices, plans, join steps, ask)
    my-sugar-mcp --docs     docs server (search_docs, fetch_doc)
    my-sugar-mcp --sandbox  fixed test data
"""
import json
import os
import sys
import urllib.error
import urllib.request

from . import __version__


def _send(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    root = "https://my-sugar.co.il/sandbox/mcp" if "--sandbox" in args else "https://my-sugar.co.il/mcp"
    url = os.environ.get("MY_SUGAR_MCP_URL") or (root + "/docs" if "--docs" in args else root)
    state = {"protocol": None}

    def relay(msg):
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "my-sugar-mcp-python/" + __version__,
        }
        if state["protocol"]:
            headers["MCP-Protocol-Version"] = state["protocol"]
        req = urllib.request.Request(url, data=json.dumps(msg).encode("utf-8"), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=60) as res:
            if res.status in (202, 204):
                return
            ctype = res.headers.get("Content-Type", "")
            text = res.read().decode("utf-8")
        if "text/event-stream" in ctype:
            for line in text.splitlines():
                if line.startswith("data:"):
                    d = line[5:].strip()
                    if d:
                        _send(json.loads(d))
            return
        if not text:
            return
        data = json.loads(text)
        if msg.get("method") == "initialize" and isinstance(data.get("result"), dict) and data["result"].get("protocolVersion"):
            state["protocol"] = data["result"]["protocolVersion"]
        _send(data)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            _send({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        try:
            relay(msg)
        except (urllib.error.URLError, OSError, ValueError) as e:
            if isinstance(msg, dict) and msg.get("id") is not None:
                _send({"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32603, "message": "Upstream error: %s" % e}})
    return 0


if __name__ == "__main__":
    sys.exit(main())
