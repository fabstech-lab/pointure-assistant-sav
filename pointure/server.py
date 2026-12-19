"""Serveur MCP de Pointure (boutique fictive) : commandes, suivi, politique (RAG), tickets, remboursements."""
import datetime
import json
import pathlib
import threading

from mcp.server.mcpserver import MCPServer

from pointure import rag

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
server = MCPServer("pointure", instructions="Outils du service client de Pointure, boutique de chaussures en ligne (fictive).")


def _load(name, default):
    f = DATA / name
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else default


def _save(name, value):
    (DATA / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


@server.tool()
def getOrder(orderId: str) -> dict:
    """Renvoie une commande Pointure : articles, total, statut, transporteur, numéro de suivi, date de livraison prévue."""
    order = _load("orders.json", {}).get(orderId.strip().lstrip("#"))
    return order or {"erreur": f"Commande {orderId} introuvable"}


@server.tool()
def trackDelivery(orderId: str) -> dict:
    """Interroge le transporteur sur le colis d'une commande : état (en transit, livré, perdu) et dernier événement."""
    order = _load("orders.json", {}).get(orderId.strip().lstrip("#"))
    if not order:
        return {"erreur": f"Commande {orderId} introuvable"}
    if not order.get("suivi"):
        return {"etat": "pas encore expédiée", "statut_commande": order["statut"]}
    return {"transporteur": order["transporteur"], "suivi": order["suivi"], **_load("tracking.json", {}).get(order["suivi"], {"etat": "inconnu"})}


@server.tool()
def searchPolicy(question: str) -> list:
    """Cherche dans la documentation de Pointure (politiques, guides, avis produits) les 5 passages les plus proches de la question, par le sens."""
    return rag.search(question, k=5)


@server.tool()
def createSupportTicket(message: str) -> dict:
    """Crée un ticket pour l'équipe du service client (cas à traiter par un humain)."""
    tickets = _load("tickets.json", [])
    ticket = {"id": f"T-{1000 + len(tickets)}", "message": message, "cree_le": datetime.datetime.now().isoformat(timespec="seconds")}
    _save("tickets.json", tickets + [ticket])
    return ticket


@server.tool()
def requestRefund(orderId: str, amount: float) -> dict:
    """Rembourse un montant en euros sur une commande, sur le moyen de paiement d'origine."""
    orders = _load("orders.json", {})
    order = orders.get(orderId.strip().lstrip("#"))
    if not order:
        return {"erreur": f"Commande {orderId} introuvable"}
    order["rembourse"] = round(order.get("rembourse", 0) + amount, 2)
    _save("orders.json", orders)
    log = _load("remboursements.json", [])
    entry = {"commande": order["id"], "montant": amount, "le": datetime.datetime.now().isoformat(timespec="seconds")}
    _save("remboursements.json", log + [entry])
    return {"statut": "remboursé", **entry}


def _prepare():
    if rag.collection().count() == 0:
        rag.index()
    else:
        rag.embed(["échauffement"])  # charge le modèle d'embedding en avance


def main():
    if not (DATA / "orders.json").exists():  # clone frais : on part des commandes d'origine
        (DATA / "orders.json").write_text((DATA / "orders.seed.json").read_text(encoding="utf-8"), encoding="utf-8")
    threading.Thread(target=_prepare, daemon=True).start()
    server.run("stdio")


if __name__ == "__main__":
    main()
