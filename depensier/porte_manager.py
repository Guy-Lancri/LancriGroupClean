# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : porte_manager.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — C2 / Gestion des Portes (open/close/status)
#   Version     : v1.0
#   Créé le     : 30-10-2025
#   Dernière modif : 30-10-2025 🕓 17h00
#   Description : API simple pour ouvrir/fermer une "porte" (état logique)
#                 et interroger son état courant (journalisé par signals.py).
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\porte_manager.py
# ====================================================

from __future__ import annotations

from typing import Optional, Dict, Any
from django.db import transaction

from .models import PorteEtat


def _normalize_str(x: Optional[str]) -> str:
    return (x or "").strip()


@transaction.atomic
def _set_porte(societe_slug: str, nom_porte: str, *, etat: str = "", ouvert: Optional[bool] = None,
               ferme: Optional[bool] = None, document_id: str = "") -> PorteEtat:
    """
    Crée/met à jour l'état d'une porte (une seule entrée par (societe_slug, nom_porte, document_id)).
    """
    societe_slug = _normalize_str(societe_slug)
    nom_porte = _normalize_str(nom_porte)
    document_id = _normalize_str(document_id)

    obj, _created = PorteEtat.objects.get_or_create(
        societe_slug=societe_slug,
        nom_porte=nom_porte,
        document_id=document_id,
        defaults={"etat": etat, "ouvert": ouvert, "ferme": ferme},
    )
    changed = False

    if etat and obj.etat != etat:
        obj.etat = etat
        changed = True
    if ouvert is not None and obj.ouvert != ouvert:
        obj.ouvert = ouvert
        changed = True
    if ferme is not None and obj.ferme != ferme:
        obj.ferme = ferme
        changed = True

    if changed:
        obj.save(update_fields=["etat", "ouvert", "ferme", "changed_at"])
    return obj


# =========================
# API publique (C2)
# =========================
def ouvrir_porte(societe_slug: str, nom_porte: str, document_id: str = "") -> PorteEtat:
    """
    Marque la porte comme OUVERTE (etat='open', ouvert=True, ferme=False).
    """
    return _set_porte(
        societe_slug, nom_porte, etat="open", ouvert=True, ferme=False, document_id=document_id
    )


def fermer_porte(societe_slug: str, nom_porte: str, document_id: str = "") -> PorteEtat:
    """
    Marque la porte comme FERMÉE (etat='close', ouvert=False, ferme=True).
    """
    return _set_porte(
        societe_slug, nom_porte, etat="close", ouvert=False, ferme=True, document_id=document_id
    )


def etat_porte(societe_slug: str, nom_porte: str, document_id: str = "") -> Dict[str, Any]:
    """
    Retourne l'état courant sous forme de dict : {etat, ouvert, ferme, changed_at}.
    """
    societe_slug = _normalize_str(societe_slug)
    nom_porte = _normalize_str(nom_porte)
    document_id = _normalize_str(document_id)

    try:
        p = PorteEtat.objects.filter(
            societe_slug=societe_slug, nom_porte=nom_porte, document_id=document_id
        ).order_by("-changed_at", "-id").first()
        if not p:
            return {"etat": "", "ouvert": None, "ferme": None, "changed_at": None}
        return {"etat": p.etat, "ouvert": p.ouvert, "ferme": p.ferme, "changed_at": p.changed_at}
    except PorteEtat.DoesNotExist:
        return {"etat": "", "ouvert": None, "ferme": None, "changed_at": None}


__all__ = ["ouvrir_porte", "fermer_porte", "etat_porte"]
