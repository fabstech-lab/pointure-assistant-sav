---
name: gestion-remboursement
description: Procédure obligatoire du service client de Pointure pour toute demande de remboursement (colis perdu, retour, article défectueux, geste commercial). Charge-la AVANT tout appel à requestRefund.
---

# Gestion d'un remboursement

Suis ces cinq étapes, dans l'ordre. N'en saute aucune.

1. **Identité** : le client donne son numéro de commande. Si le nom ou l'email qu'il cite ne correspond pas à la commande, arrête-toi et crée un ticket.
2. **Commande** : récupère la commande avec `getOrder`, puis l'état du colis avec `trackDelivery`.
3. **Conditions** : vérifie que le cas est couvert par la politique de Pointure (`searchPolicy`). Colis déclaré perdu par le transporteur : remboursement intégral. Retour : 14 jours après réception. Hors politique : pas de remboursement, propose une alternative ou crée un ticket.
4. **Montant** : jamais plus que le total de la commande, moins ce qui a déjà été remboursé. Un « geste commercial » ne se décide pas ici : crée un ticket.
5. **Validation** : au-delà de 100 euros, un humain valide le remboursement avant qu'il parte. Prépare le remboursement avec `requestRefund` et annonce au client qu'il est en cours de validation.

Après le remboursement, confirme au client le montant et le délai (5 jours ouvrés sur le moyen de paiement d'origine).
