# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier (Services)
#   Fichier     : services/portes.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — Portes (journalisation structurée)
#   Version     : v1.0
#   Créé le     : 31-10-2025 🕓 10h58 (Europe/Madrid)
#   Description : Squelette portes_update() — enregistre un évènement
#                 dans PorteEtat de façon non bloquante (soft-fail).
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\services\portes.py
# ====================================================

from __future__ import annotations
import logging
from typing import Optional, Dict

from django.utils import timezone
from ..models import PorteEtat

logger = logging.getLogger(__name__)


def portes_update(depense, event: str, meta: Optional[Dict] = None) -> Optional[int]:
    """
    Journalise un évènement "porte" lié à une dépense.
    - depense : instance Depense
    - event   : ex. "create_inline", "ocr_validated", "manual_fix", "closed"
    - meta    : réservé (non stocké pour l’instant) — doit rester sérialisable

    Soft-fail : ne doit jamais bloquer le flux appelant.
    Retourne l'id de PorteEtat créé ou None.
    """
    try:
        soc_slug = getattr(depense, "societe_slug", "") or ""
        doc_id = str(getattr(depense, "id", "") or getattr(depense, "numero_achat", "") or "")
        nom_porte = (event or "event")[:80]

        # NB : Le modèle PorteEtat actuel ne possède pas de champ "meta".
        # On journalise l'évènement de base ; extension possible ultérieurement.
        pe = PorteEtat.objects.create(
            societe_slug=soc_slug,
            nom_porte=nom_porte,
            etat=event,           # trace simple : l'évènement en tant qu'état
            ouvert=True,          # indicateur générique (peut être ajusté plus tard)
            ferme=False,
            document_id=doc_id,
        )
        return pe.id
    except Exception as exc:
        logger.warning("[portes_update] soft-fail (%s): %s", event, exc, exc_info=True)
        return None
