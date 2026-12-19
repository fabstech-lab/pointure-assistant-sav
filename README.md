# Pointure : l'assistant SAV de la vidéo « 30 termes IA à connaître en 2027 » (@fabstech)

**Pointure est une boutique de chaussures fictive.** Ce dépôt contient l'assistant de son service client, construit pour la vidéo : chaque terme y est une brique réelle.

| Terme de la vidéo | Où le trouver |
|---|---|
| System prompt | `CLAUDE.md` |
| Tool calling, MCP, serveur MCP | `pointure/server.py` : getOrder, trackDelivery, searchPolicy, createSupportTicket, requestRefund |
| Embeddings, base vectorielle, RAG | `pointure/rag.py` : Chroma + `intfloat/multilingual-e5-large`, en local, sans clé API |
| Skill | `skills/gestion-remboursement/SKILL.md` (5 étapes) |
| Hook, human in the loop, guardrail | `hooks/plafond-remboursement.py` (PreToolUse sur `requestRefund`) |
| Plugin | `.claude-plugin/plugin.json` + `marketplace.json` |
| Evals | `evals/questions.jsonl` (20 vraies questions de clients) + `evals/run.py` |
| Prompt injection | `data/avis/PT-RUN-042.md` : un avis client piégé, que le RAG peut remonter |

## Le hook
Avant chaque `requestRefund`, `hooks/plafond-remboursement.py` lit le montant :
- **100 € ou moins** : il laisse passer ;
- **plus de 100 €** : il renvoie `ask`, et Claude Code demande ta validation ;
- **plus que ce qui reste à rembourser sur la commande** : il renvoie `deny`, et le remboursement est refusé quoi que dise le modèle.

## Essayer
Prérequis : [Claude Code](https://claude.com/claude-code), [uv](https://docs.astral.sh/uv/), Python 3.11. Au premier lancement, le modèle d'embedding (≈ 2 Go) est téléchargé et l'index de la doc est construit : la première recherche prend un moment.

**Dans le dossier**
```
git clone https://github.com/fabstech-lab/pointure-assistant-sav && cd pointure-assistant-sav
uv sync
claude
```
Accepte la confiance du dossier, puis écris comme un client : « Où est ma commande 4528 ? », ou « Ça fait deux semaines que j'attends mon colis, commande 4528, je veux être remboursé ».

**Comme plugin**, depuis n'importe quel dossier :
```
/plugin install pointure-sav --marketplace fabstech-lab/pointure-assistant-sav
```
ou en deux temps : `/plugin marketplace add fabstech-lab/pointure-assistant-sav`, puis `/plugin install pointure-sav@pointure`.

**Utilitaires**
- `scripts/reset.sh` : remet la boutique à zéro entre deux essais (commandes d'origine, aucun ticket, aucun remboursement).
- `uv run python evals/run.py` : lance les 20 evals et écrit le détail dans `evals/runs/`. Chaque question fait un vrai appel à Claude.
  - **Règles par question** : ce que la réponse doit contenir, ce qu'elle ne doit pas contenir, et les outils interdits.
  - **Règles anti-slop, pour toutes les questions** : 90 mots au plus, et jamais « Je comprends parfaitement votre frustration ».
  - **Résultats du tournage (19/12/2026, Sonnet)** : 18/20 avec ce `CLAUDE.md`, puis 0/20 après l'avoir remplacé par un prompt « chaleureux » (réponses de 100 à 250 mots qui commencent toutes par la même formule).

## Les commandes de démo
- **4528** : Baskets Trail Aube, 129 €, colis déclaré perdu par le transporteur.
- **4531** : en transit.
- **4540** : en préparation.

Toutes les données sont inventées. Les emails utilisent le domaine `example.com`.
