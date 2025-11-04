# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier (Services)
#   Fichier     : services/messagerie.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — B1/B3 Portes “Messagerie” (mail + WhatsApp)
#   Version     : v1.1
#   Créé le     : 01-11-2025 🕓 09h10 (Europe/Madrid)
#   Dernière modif : 01-11-2025 🕓 09h32 (Europe/Madrid)
#   Description : Messagerie unifiée :
#                 - recevoir_message() : flux entrant (mail/WhatsApp) → portes_update("message_in")
#                 - envoyer_message()  : flux sortant (alerte, confirmation) → portes_update("message_out")
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\services\messagerie.py
# ====================================================

import logging
from typing import Optional, Dict, Any

from django.utils import timezone  # réservé, si time-stamping message
from .portes import portes_update   # ✅ journalisation centralisée

logger = logging.getLogger(__name__)

# ====================================================
# 🔹 FONCTION — Réception message entrant
# ====================================================
def recevoir_message(source: str, payload: Dict[str, Any]) -> bool:
    """
    Traite un message entrant (mail ou WhatsApp).
    - source : 'mail' | 'whatsapp'
    - payload : dict (societe_slug, message_id, from, text, attachments[...], etc.)
    """
    try:
        # Journal centralisé
        portes_update(
            depense=None,                # pas de dépense encore, on journalise le flux
            event="message_in",
            meta={
                "source": source,
                "societe_slug": payload.get("societe_slug", ""),
                "message_id": payload.get("message_id", ""),
            },
        )
        logger.info("[messagerie] Entrant %s reçu (id=%s)", source, payload.get("message_id", ""))
        return True
    except Exception as e:
        logger.warning("[messagerie] Erreur réception %s : %s", source, e, exc_info=True)
        return False


# ====================================================
# 🔹 FONCTION — Envoi message sortant
# ====================================================
def envoyer_message(destination: str, contenu: str, meta: Optional[Dict[str, Any]] = None) -> bool:
    """
    Envoie un message sortant (mail ou WhatsApp).
    - destination : adresse mail ou n° WhatsApp
    - contenu     : texte court (lien, alerte, confirmation)
    - meta        : {societe_slug?, ref?, depense_id?, type?}
    """
    try:
        # Ici : appel réel SMTP / API WhatsApp à intégrer plus tard.
        # Journal centralisé
        portes_update(
            depense=None,
            event="message_out",
            meta={
                "destination": destination,
                "societe_slug": (meta or {}).get("societe_slug", ""),
                "ref": (meta or {}).get("ref", ""),
                "type": (meta or {}).get("type", "info"),
            },
        )
        logger.info("[messagerie] Sortant simulé vers %s", destination)
        return True
    except Exception as e:
        logger.warning("[messagerie] Erreur envoi message : %s", e, exc_info=True)
        return False
