# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier (Services)
#   Fichier     : services/ocr_to_depense.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — B4 OCR → Dépense (auto-création complète)
#   Version     : v1.0
#   Créé le     : 01-11-2025 🕓 10h10 (Europe/Madrid)
#   Description : Transforme un résultat OCR enrichi en dépense :
#                 - crée ou relie le Magasin
#                 - crée la Dépense
#                 - rattache le Justificatif original
#                 - renvoie l’instance Depense et ses infos
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\services\ocr_to_depense.py
# ====================================================

from __future__ import annotations
import logging
from typing import Dict, Optional, Any
from django.utils import timezone
from django.db import transaction

from ..models import Depense, Magasin, Justificatif
from .portes import portes_update  # journalisation

logger = logging.getLogger(__name__)

@transaction.atomic
def creer_depense_depuis_ocr(ocr_data: Dict[str, Any], societe_slug: str, fichier_path: str) -> Optional[Depense]:
    """
    B4 : Crée automatiquement une dépense à partir d’un résultat OCR enrichi.
    Étapes :
      1) Créer / relier le magasin si présent
      2) Créer la dépense avec montant, date, commentaire OCR
      3) Créer un justificatif original rattaché
      4) Journaliser via portes_update()
    Retour : instance Depense ou None si échec.
    """
    try:
        if not societe_slug:
            raise ValueError("societe_slug manquant")

        # 1️⃣ Magasin
        mag = None
        nom_mag = (ocr_data.get("magasin") or "").strip()
        if nom_mag:
            mag, _ = Magasin.objects.get_or_create(
                societe_slug=societe_slug,
                nom__iexact=nom_mag,
                defaults={"nom": nom_mag},
            )

        # 2️⃣ Dépense
        dep = Depense.objects.create(
            societe_slug=societe_slug,
            magasin=mag,
            date=ocr_data.get("date") or timezone.now().date(),
            montant_total=float(ocr_data.get("montant") or 0),
            commentaire=f"OCR auto ({ocr_data.get('engine','?')})",
        )

        # 3️⃣ Justificatif (original)
        Justificatif.objects.create(
            depense=dep,
            fichier=fichier_path,
            est_original=True,
            langue=ocr_data.get("lang") or "fr",
            note=f"OCR {ocr_data.get('engine','none')}",
            source="ocr",
        )

        # 4️⃣ Journalisation Portes (soft-fail)
        try:
            portes_update(
                dep,
                "ocr_auto_created",
                {"montant": float(dep.montant_total), "magasin": nom_mag},
            )
        except Exception as e:
            logger.warning("[B4] portes_update soft-fail: %s", e)

        return dep

    except Exception as e:
        logger.error("[B4] Échec création dépense OCR: %s", e, exc_info=True)
        return None
