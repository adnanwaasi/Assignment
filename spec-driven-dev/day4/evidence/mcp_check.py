"""
Drive the Playwright MCP server (the same entry as .mcp.json) over stdio, using only its
MCP tools, to run the brief's prompt:
  "Navigate to localhost:3000, click Enable Peak Load, add Trail Running Shoes to the cart,
   proceed to checkout, fill in the form, click Pay Now, wait 15 seconds and report
   exactly what appears on screen."

Usage: python3 -I mcp_check.py <output-file>
"""
import json
import re
import subprocess
import sys

OUT = sys.argv[1]
WORKDIR = "/tmp/mcpwork"
proc = subprocess.Popen(
    ["npx", "-y", "@playwright/mcp@latest", "--headless", "--isolated",
     "--executable-path", "/usr/bin/google-chrome"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
    cwd=WORKDIR,  # the server writes page snapshots as files here
)
_id = 0
log = []


def rpc(method, params=None, notify=False):
    global _id
    msg = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        msg["params"] = params
    if not notify:
        _id += 1
        msg["id"] = _id
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    if notify:
        return None
    while True:
        line = proc.stdout.readline()
        if not line:
            raise RuntimeError("MCP server closed")
        m = json.loads(line)
        if m.get("id") == _id:
            return m


def tool(name, args):
    res = rpc("tools/call", {"name": name, "arguments": args})
    text = "\n".join(c.get("text", "") for c in res.get("result", {}).get("content", []) if c.get("type") == "text")
    # This server version links the accessibility snapshot as a .yml file; read it in.
    m = re.search(r"\[Snapshot\]\(([^)]+\.yml)\)", text)
    if m:
        import os
        text += "\n" + open(os.path.join(WORKDIR, m.group(1))).read()
    is_err = res.get("result", {}).get("isError", False) or "error" in res
    log.append({"tool": name, "args": args, "isError": is_err})
    if is_err:
        print(f"[tool error] {name} {args}: {(text or json.dumps(res))[:400]}", file=sys.stderr)
    return text


def fresh():
    return tool("browser_snapshot", {})


def ref(snapshot, role, name):
    m = re.search(rf'{role} "{re.escape(name)}"[^\n]*\[ref=([a-z0-9]+)\]', snapshot)
    if not m:
        open("/tmp/mcpwork/last-snapshot.txt", "w").write(snapshot)
        raise RuntimeError(f"no {role} '{name}' in snapshot (saved to /tmp/mcpwork/last-snapshot.txt)")
    return m.group(1)


rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "retailflow-check", "version": "1"}})
rpc("notifications/initialized", notify=True)

snap = tool("browser_navigate", {"url": "http://localhost:3000"})
# Server must be OFF before this script runs (checked by the caller). One click turns it ON;
# wait for the page to show the server's reply before going on.
tool("browser_click", {"element": "Enable Peak Load button", "target": ref(fresh(), "button", "Enable Peak Load")})
tool("browser_wait_for", {"text": "Disable Peak Load"})
snap = fresh()
peak_state_seen = "ON" if "Disable Peak Load" in snap else "NOT ON"
peak_line = re.search(r'Peak load:[^\n]*\n[^\n]*', snap)
add_ref = re.search(r'button "Add to Cart" \[ref=([a-z0-9]+)\]', fresh()).group(1)  # first card = Trail Running Shoes
snap = tool("browser_click", {"element": "Add to Cart (Trail Running Shoes)", "target": add_ref})
badge = re.search(r'button "Open cart"[^\n]*\n\s*- generic[^\n]*: (\d+)', fresh())
print("cart badge after Add to Cart:", badge.group(1) if badge else "?", file=sys.stderr)
snap = tool("browser_click", {"element": "cart button", "target": ref(fresh(), "button", "Open cart")})
snap = tool("browser_click", {"element": "Checkout button", "target": ref(fresh(), "button", "Checkout")})
tool("browser_wait_for", {"text": "Payment Details"})
snap = fresh()
for label, value in [("Full name", "Sam Shopper"), ("Email", "sam@example.com"), ("Card number", "4242 4242 4242 4242"), ("Expiry", "12/28"), ("CVV", "123")]:
    tool("browser_type", {"element": label, "target": ref(fresh(), "textbox", label), "text": value})
snap = tool("browser_click", {"element": "Pay Now button", "target": ref(fresh(), "button", "Pay Now")})
after_click = tool("browser_snapshot", {})
tool("browser_wait_for", {"time": 15})
after_15s = tool("browser_snapshot", {})

# leave the app as we found it: peak load off
tool("browser_navigate", {"url": "http://localhost:3000"})
tool("browser_click", {"element": "peak toggle (turn back off)", "target": ref(fresh(), "button", "Enable Peak Load")})
tool("browser_wait_for", {"time": 1})
tool("browser_close", {})
proc.terminate()


def page_part(s):
    # keep just the checkout card part of the accessibility snapshot
    i = s.find('heading "Payment Details"')
    return s[i:i + 1500] if i >= 0 else s[:1500]


report = {
    "peak_load_during_test": peak_state_seen,
    "tools_called": log,
    "snapshot_right_after_pay_now": page_part(after_click),
    "snapshot_after_15_seconds": page_part(after_15s),
}
open(OUT, "w").write(json.dumps(report, indent=2))
print(report["snapshot_right_after_pay_now"])
print("=" * 60)
print(report["snapshot_after_15_seconds"])
print("tool calls:", len(log), "errors:", sum(1 for t in log if t["isError"]))
