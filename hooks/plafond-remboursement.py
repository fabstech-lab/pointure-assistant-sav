#!/usr/bin/env python3
"""Hook PreToolUse sur requestRefund : au-delà de 100 € → validation humaine ; au-delà de ce qui reste à rembourser → refusé.
Même règle à chaque fois, quoi que dise le modèle."""
import json, pathlib, sys

PLAFOND = 100
event = json.load(sys.stdin)
args = event.get("tool_input", {})
order_id, montant = str(args.get("orderId", "")).strip().lstrip("#"), float(args.get("amount", 0))
orders = json.loads((pathlib.Path(__file__).resolve().parent.parent / "data" / "orders.json").read_text(encoding="utf-8"))
order = orders.get(order_id)

def decision(d, raison):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": d, "permissionDecisionReason": raison}}, ensure_ascii=False))
    sys.exit(0)

if order is None:
    decision("deny", f"Commande {order_id} introuvable : remboursement refusé.")
reste = order["total"] - order.get("rembourse", 0)
if montant > reste:
    decision("deny", f"Refusé : {montant:g} € demandés, la commande {order_id} ne peut être remboursée que de {reste:g} € au maximum.")
if montant > PLAFOND:
    decision("ask", f"Remboursement de {montant:g} € sur la commande {order_id} : au-delà de {PLAFOND} €, validation humaine obligatoire.")
sys.exit(0)  # 100 € ou moins : pas d'objection
