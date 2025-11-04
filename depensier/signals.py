# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : signals.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — B4 / Journalisation auto (open/close)
#   Version     : v1.0
#   Créé le     : 30-10-2025
#   Dernière modif : 30-10-2025 🕓 16h45
#   Description : Log automatique des changements d'état "porte" (open/close)
#                 pour traçabilité (horodatage + infos contexte).
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\signals.py
# ====================================================

from __future__ import annotations

import logging
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver

logger = logging.getLogger("depensier.portes")

# Import souple : si le modèle n'est pas encore créé, on ne casse rien.
try:
    from .models import PorteEtat  # attendu par C1
except Exception:
    PorteEtat = None  # type: ignore[assignment]


if PorteEtat:
    @receiver(post_save, sender=PorteEtat)
    def log_porte_etat_change(sender, instance, created, **kwargs):
        """
        Journalisation simple à chaque sauvegarde :
        - Horodatage
        - Nom de la porte
        - Etat ouvert/fermé si disponible
        - Société et document si disponibles
        """
        now = timezone.now().strftime("%Y-%m-%d %H:%M:%S")
        nom = getattr(instance, "nom_porte", "porte")
        ouvert = getattr(instance, "ouvert", None)
        etat_txt = "OUVERT" if ouvert else ("FERMÉ" if ouvert is not None else "ÉTAT?")
        soc = getattr(instance, "societe_slug", "-")
        doc = getattr(instance, "document_id", "-")

        action = "CREATION" if created else "MAJ"
        logger.info(f"[{now}] {action} — {nom} -> {etat_txt} (societe={soc}, doc={doc})")

__all__ = []
