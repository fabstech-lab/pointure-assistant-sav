"""Résume un flux claude -p --output-format stream-json : outils appelés, résultats, réponse, coût."""
import json, sys
for l in sys.stdin:
    try:
        e = json.loads(l)
    except ValueError:
        print("RAW", l[:200].rstrip()); continue
    t = e.get("type")
    if t == "system" and e.get("subtype") == "init":
        print("MCP:", e.get("mcp_servers"))
    elif t == "assistant":
        for c in e["message"]["content"]:
            if c["type"] == "tool_use": print("TOOL", c["name"], json.dumps(c["input"], ensure_ascii=False))
            elif c["type"] == "text": print("TXT", c["text"][:600])
    elif t == "user":
        for c in e["message"]["content"]:
            if isinstance(c, dict) and c.get("type") == "tool_result": print("RES", str(c.get("content"))[:300])
    elif t == "result":
        print("COST", e.get("total_cost_usd"), "turns", e.get("num_turns"), "denials", e.get("permission_denials"))
