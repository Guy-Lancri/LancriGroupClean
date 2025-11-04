# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier (Adapters)
#   Fichier     : adapters/whatsapp.py
#   Auteur      : Nathalie
#   Ticket      : 3.5 — Relais entrants (WhatsApp) · B3
#   Version     : v1.0
#   Créé le     : 01-11-2025 (Europe/Madrid)
#   Description : Squelette d’adaptateur WhatsApp (Cloud API / Twilio) :
#                 - récupère un fichier direct si présent (request.FILES["file"])
#                 - sinon expose des métadonnées (media_id / MediaUrl0) pour un
#                   futur téléchargeur (B3)
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\adapters\whatsapp.py
# ====================================================

from __future__ import annotations
from typing import Optional, Tuple, Dict

from django.http import HttpRequest


def extract_whatsapp_payload(request: HttpRequest) -> Tuple[Optional[object], Dict]:
    """
    Entrée : webhook WhatsApp (Cloud API Meta ou Twilio).
    Sortie :
      - django_file (si le relais a déjà uploadé le média dans request.FILES)
      - meta : infos utiles, y compris 'remote_url' ou 'media_id' si pas de fichier

    Modes pris en charge :
      1) Direct upload (relais interne) :
         - request.FILES["file"] (ou première clé fichier disponible)

      2) Twilio (form-encoded) :
         - MediaUrl0, MediaContentType0, NumMedia, From, To, Body

      3) Meta Cloud API (JSON) :
         - entry[].changes[].value.messages[].image|document with id / mime_type / sha256
         - Ici on lit les champs usuels si mappés par le relais vers POST.
    """
    files = request.FILES
    # Mode 1 : fichier déjà présent
    file_obj = files.get("file")
    if not file_obj and files:
        # Prendre le premier fichier disponible
        first_key = next(iter(files.keys()))
        file_obj = files.get(first_key)

    meta: Dict = {
        "from": request.POST.get("From", "") or request.POST.get("from", ""),
        "to": request.POST.get("To", "") or request.POST.get("to", ""),
        "body": request.POST.get("Body", "") or request.POST.get("body", ""),
        "provider": request.POST.get("provider", ""),  # ex: "twilio" / "meta"
        "content_type": getattr(file_obj, "content_type", "") if file_obj else (
            request.POST.get("MediaContentType0", "")
        ),
        "filename": getattr(file_obj, "name", "") if file_obj else "",
        # Hints “remote” pour B3 (si pas de fichier direct)
        "remote_url": request.POST.get("MediaUrl0", "") or request.POST.get("media_url", ""),
        "media_id": request.POST.get("media_id", "") or request.POST.get("MediaId0", ""),
        "num_media": request.POST.get("NumMedia", ""),
    }

    return file_obj, meta
