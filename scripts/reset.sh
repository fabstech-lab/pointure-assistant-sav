#!/bin/sh
# Remet la boutique à zéro entre deux prises : commandes d'origine, aucun ticket, aucun remboursement.
cd "$(dirname "$0")/.." && cp data/orders.seed.json data/orders.json && rm -f data/tickets.json data/remboursements.json && echo "Pointure remise à zéro"
