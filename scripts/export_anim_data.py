"""Exporte les données réelles utilisées par les animations de la vidéo (tokens, embeddings, recherche)."""
import json, pathlib, sys
import numpy as np, tiktoken
from pointure import rag

out = pathlib.Path(sys.argv[1])
enc = tiktoken.get_encoding("o200k_base")
def toks(s):
    return [enc.decode([t]) for t in enc.encode(s)]
phrases_tok = ["Où est ma commande 4528 ?", "La capitale de la France est", "Mes chaussures sont trop petites, comment je les renvoie ?"]
(out / "tokens.json").write_text(json.dumps({"tokenizer": "o200k_base (tokenizer public d'OpenAI)", "phrases": {p: toks(p) for p in phrases_tok}}, ensure_ascii=False, indent=1))

carte = {
    "retour": ["Je veux retourner mon produit.", "Comment renvoyer mon colis ?", "Je voudrais être remboursé."],
    "question": ["Mes chaussures sont trop petites, comment je les renvoie ?"],
    "doc": ["Politique de retour et de remboursement"],
    "autres": ["Vous livrez en Suisse ?", "Je peux payer en trois fois ?", "Comment laver des baskets en toile ?", "Quelle pointure pour un enfant de 6 ans ?", "Ma semelle s'est décollée."],
}
textes = [t for v in carte.values() for t in v]
V = np.array(rag.embed(textes, "query: "))
V /= np.linalg.norm(V, axis=1, keepdims=True)
C = V - V.mean(0)
_, _, Wt = np.linalg.svd(C, full_matrices=False)
XY = C @ Wt[:2].T
XY = (XY - XY.min(0)) / (XY.max(0) - XY.min(0))  # 0…1 sur chaque axe
pts, i = [], 0
for groupe, liste in carte.items():
    for t in liste:
        pts.append({"texte": t, "groupe": groupe, "x": round(float(XY[i, 0]), 3), "y": round(float(XY[i, 1]), 3)}); i += 1
q = textes.index(carte["question"][0])
sim = {t: round(float(V[q] @ V[j]), 3) for j, t in enumerate(textes)}
(out / "embeddings.json").write_text(json.dumps({"modele": rag.MODEL, "dimensions": int(V.shape[1]), "projection": "ACP (2 premiers axes)",
    "vecteur_question_debut": [round(float(x), 3) for x in V[q][:8]], "points": pts, "similarite_avec_question": sim}, ensure_ascii=False, indent=1))

recherches = {qq: rag.search(qq, 5) for qq in ["Mes chaussures sont trop petites, comment je les renvoie ?", "colis perdu remboursement"]}
(out / "recherche-top5.json").write_text(json.dumps(recherches, ensure_ascii=False, indent=1))
(out / "hook-plafond-remboursement.py").write_text((pathlib.Path(__file__).resolve().parent.parent / "hooks" / "plafond-remboursement.py").read_text())
(out / "catalogue-tokens.json").write_text(json.dumps({"produits": 2000, "tokens_claude": 147163, "tokens_o200k": 116919,
    "mesure": "claude -p --model haiku, différence avec/sans catalogue, 2026-12-19",
    "prix_entree_usd_par_million": 2, "modele_prix": "Claude Sonnet 5.5", "source_prix": "platform.claude.com/docs/en/about-claude/pricing, lu le 2026-12-19"}, ensure_ascii=False, indent=1))
print("ok", [p.name for p in out.iterdir()])
