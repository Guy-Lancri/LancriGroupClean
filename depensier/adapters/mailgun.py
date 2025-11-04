# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier (Adapters)
#   Fichier     : adapters/mailgun.py
#   Auteur      : Nathalie
#   Ticket      : 3.5 — Relais entrants (Mail) · B3
#   Version     : v1.0
#   Créé le     : 01-11-2025 (Europe/Madrid)
#   Description : Squelette d’adaptateur Mailgun :
#                 - extrait l’attachement principal (PDF/JPG/PNG…)
#                 - retourne (django_file, meta) pour services.inbox.ingest_uploaded_file
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\adapters\mailgun.py
# ====================================================

from __future__ import annotations
from typing import Optional, Tuple, Dict

from django.http import HttpRequest


def _first_non_empty(*vals):
    for v in vals:
        if v:
            return v
    return None


def extract_mailgun_payload(request: HttpRequest) -> Tuple[Optional[object], Dict]:
    """
    Entrée : webhook Mailgun (form-data).
    Sortie :
      - django_file (ou None si rien)
      - meta : {"from":..., "subject":..., "filename":..., "content_type":...}
    Champs usuels Mailgun :
      - request.POST["subject"], request.POST["from"]
      - pièces : request.FILES["attachment-1"], ["attachment-2"], … (ou "file")
    """
    files = request.FILES
    # Priorité aux clés 'attachment-*' (convention Mailgun)
    file_obj = (
        files.get("attachment-1")
        or files.get("attachment")
        or files.get("file")
    )

    # Fallback : s’il y a d’autres clés fichier, prendre la première
    if not file_obj and files:
        first_key = next(iter(files.keys()))
        file_obj = files.get(first_key)

    meta = {
        "from": request.POST.get("from", ""),
        "subject": request.POST.get("subject", ""),
        "filename": getattr(file_obj, "name", "") if file_obj else "",
        "content_type": getattr(file_obj, "content_type", "") if file_obj else "",
        # Optionnel : Message-Id, to, timestamp…
        "message_id": _first_non_empty(
            request.POST.get("Message-Id"),
            request.POST.get("message-id"),
            request.POST.get("MessageId"),
        ) or "",
        "to": request.POST.get("recipient", "") or request.POST.get("to", ""),
    }
    return file_obj, meta
