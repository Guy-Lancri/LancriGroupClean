# ====================================================
#   Projet      : LancriGroup
#   Module      : OCR / Passerelle WhatsApp
#   Fichier     : views.py
#   Auteur      : Nathalie (pour Guy / Bernard)
#   Ticket      : C3 — Création automatique Dépense (OCR → Dépensier)
#   Version     : v1.2
#   Créé le     : 03-11-2025 06h55 (Europe/Madrid) 🕓
#   Dernière modif : 03-11-2025 07h45 (Europe/Madrid) 🕓
#   Description : Liaison OCR → Dépensier via ocr_bridge
#   Chemin      : C:\Users\Guy\LancriGroup\ocr\views.py
# ====================================================

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
import hashlib

from django.http import JsonResponse, HttpRequest
from django.http import HttpResponse
from django.conf import settings
import json
from django.views.decorators.csrf import csrf_exempt

from .whatsapp import decide_outgoing
from .models import WhatsAppExchange as Log
from depensier.ocr_bridge import create_depense_from_dict  # 🔹 liaison C3

# … (code inchangé jusqu’à la fonction whatsapp_webhook) …

@csrf_exempt
def whatsapp_webhook(request: HttpRequest):
    if request.method != "POST":
        return JsonResponse({"ok": False, "detail": "POST seulement"}, status=405)

    incoming = parse_incoming(request)
    
    # Commandes texte (AIDE / STATUT / STOP)
    # --- Validation manuelle : OUI / NON ---
    if incoming.text and incoming.text.upper() in ("OUI", "NON"):
        decision = incoming.text.upper()
        couleur = "🟢" if decision == "OUI" else "🔴"
        msg = f"{couleur} Facture {'acceptée' if decision == 'OUI' else 'refusée'}."
        log_in(kind=Log.KIND_COMMAND, status=Log.ST_NONE,
               phone=incoming.phone, language=incoming.language,
               message_text=decision)
        log_out(kind=Log.KIND_REPLY, status=Log.ST_NONE,
                phone=incoming.phone, language=incoming.language,
                message_text=msg)
        return JsonResponse({"ok": True, "message": msg})

    if incoming.text:
        log_in(kind=Log.KIND_COMMAND, status=Log.ST_NONE,
               phone=incoming.phone, language=incoming.language,
               message_text=incoming.text)
        out = decide_outgoing({
            "type": "COMMAND",
            "language": incoming.language,
            "command": incoming.text,
            "last_status_summary": ""
        })
        if out.get("send"):
            log_out(kind=Log.KIND_REPLY, status=Log.ST_NONE,
                    phone=incoming.phone, language=out.get("lang"),
                    message_text=out.get("text"))
        return JsonResponse({"ok": True, "out": out})

    # Photo reçue
    if incoming.file_bytes:
        file_hash = sha256_bytes(incoming.file_bytes)
        log_in(kind=Log.KIND_PHOTO, status=Log.ST_NONE,
               phone=incoming.phone, language=incoming.language,
               file_hash=file_hash, message_text=incoming.filename)

        # OCR stub ou vrai OCR
        ocr = run_ocr_stub(incoming.file_bytes, incoming.language)

        # 🔹 Création automatique Dépense (OCR → Dépensier)
        if ocr.ok:
            depense_data = {
                "amount": ocr.amount,
                "date": ocr.date_str,
                "store": ocr.store,
                "language": incoming.language,
                "societe_slug": "lancrigroup",  # à adapter selon contexte
            }
            created = create_depense_from_dict(depense_data)
            if created.ok:
                out = decide_outgoing({
                    "type": "OCR_RESULT",
                    "language": incoming.language,
                    "ocr": {
                        "status": "OK",
                        "expense_id": created.expense_id,
                        "amount": ocr.amount,
                        "date": ocr.date_str,
                        "store": ocr.store
                    }
                })
                Log.objects.filter(file_hash=file_hash, direction=Log.DIR_IN).update(status=Log.ST_OK)
            else:
                out = decide_outgoing({
                    "type": "OCR_RESULT",
                    "language": incoming.language,
                    "ocr": {"status": "INCOMPLETE", "missing_fields": ["date","total"]}
                })
        else:
            out = decide_outgoing({
                "type": "OCR_RESULT",
                "language": incoming.language,
                "ocr": {"status": "OCR_FAIL"}
            })

        if out.get("send"):
            log_out(kind=Log.KIND_REPLY, status=out["ocr"]["status"] if "ocr" in out else Log.ST_NONE,
                    phone=incoming.phone, language=out.get("lang"),
                    file_hash=file_hash, message_text=out.get("text"))

        return JsonResponse({"ok": True, "out": out, "hash": file_hash})

    return JsonResponse({"ok": False, "detail": "Aucun texte ni fichier"})

# ===== Webhook WhatsApp Cloud (Meta) =====
@csrf_exempt
def meta_webhook(request: HttpRequest):
    # Vérification du token (challenge Meta en GET)
    if request.method == "GET":
        if request.GET.get("hub.verify_token") == getattr(settings, "META_VERIFY_TOKEN", ""):
            return HttpResponse(request.GET.get("hub.challenge", ""))
        return HttpResponse(status=403)

    if request.method != "POST":
        return JsonResponse({"ok": False, "detail": "POST seulement"}, status=405)

    try:
        payload = json.loads(request.body.decode("utf-8"))
        change = payload["entry"][0]["changes"][0]["value"]
        messages = change.get("messages", [])
        if not messages:
            return JsonResponse({"ok": True, "detail": "no message"})

        msg = messages[0]
        phone = msg.get("from") or ""
        text  = (msg.get("text") or {}).get("body")
        lang  = "FR"  # fallback simple; pourra venir du profil contact Meta

        # On réutilise la logique existante du webhook interne
        request.POST = request.POST.copy()
        request.POST["phone"] = phone
        request.POST["language"] = lang
        if text:
            request.POST["text"] = text
        return whatsapp_webhook(request)

    except Exception:
        return JsonResponse({"ok": False, "detail": "payload invalide"}, status=400)
