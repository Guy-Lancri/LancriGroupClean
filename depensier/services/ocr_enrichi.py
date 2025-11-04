# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier (Services)
#   Fichier     : services/ocr_enrichi.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — B3 OCR enrichi (Google + fallback local)
#   Version     : v1.0
#   Créé le     : 01-11-2025 🕓 09h55 (Europe/Madrid)
#   Description : Pipeline OCR enrichi :
#                 - ocr_analyser_document(path_fichier, source, fallback)
#                 - ocr_google(path_fichier)
#                 - ocr_paddle(image_bytes)
#                 Standardise la sortie (texte, montant, date, magasin, langue).
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\services\ocr_enrichi.py
# ====================================================

from __future__ import annotations
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

# Placeholders d’import ; à brancher réellement plus tard
try:
    from google_services.document_ai import parse_invoice as _google_parse_invoice
except Exception:  # soft
    _google_parse_invoice = None

try:
    # ex: from paddleocr import PaddleOCR
    _have_paddle = False  # à activer lors du câblage
except Exception:
    _have_paddle = False


def ocr_analyser_document(path_fichier: str, source: str = "ocr", fallback: bool = True) -> Dict[str, Any]:
    """
    B3 : Orchestration OCR.
    1) Tente Google Document AI (si dispo)
    2) Sinon / échec : fallback local (PaddleOCR) si autorisé
    Retour standardisé :
      {
        "ok": True/False,
        "texte": str,
        "magasin": str|None,
        "montant": float|None,
        "date": "YYYY-MM-DD"|None,
        "lang": "fr/es/en/..."|None,
        "engine": "google"|"paddle"|"none",
        "source": source,
    }
    """
    try:
        # Essai Google
        if _google_parse_invoice is not None:
            try:
                res = ocr_google(path_fichier)
                if res.get("ok"):
                    res["source"] = source
                    return res
            except Exception as e:
                logger.warning("[B3] Google OCR soft-fail: %s", e, exc_info=True)

        # Fallback Paddle
        if fallback:
            try:
                res = _ocr_fallback_paddle(path_fichier)
                res["source"] = source
                return res
            except Exception as e:
                logger.warning("[B3] Paddle fallback soft-fail: %s", e, exc_info=True)

        # Aucun moteur
        return {
            "ok": False, "texte": "", "magasin": None, "montant": None, "date": None,
            "lang": None, "engine": "none", "source": source
        }
    except Exception as e:
        logger.warning("[B3] ocr_analyser_document soft-fail: %s", e, exc_info=True)
        return {
            "ok": False, "texte": "", "magasin": None, "montant": None, "date": None,
            "lang": None, "engine": "none", "source": source
        }


def ocr_google(path_fichier: str) -> Dict[str, Any]:
    """
    Adapter autour de google_services.document_ai.parse_invoice(path).
    Attendu de parse_invoice :
      {
        "raw_text": "...",
        "magasin": "Nom",
        "montant": 123.45,
        "date": "2025-10-31",
        "lang": "fr" (optionnel),
      }
    """
    if _google_parse_invoice is None:
        return {"ok": False, "texte": "", "magasin": None, "montant": None, "date": None, "lang": None, "engine": "google"}

    infos = _google_parse_invoice(path_fichier)  # peut lever -> géré en amont
    texte = (infos.get("raw_text") or "").strip()
    magasin = (infos.get("magasin") or None)
    date = (infos.get("date") or None)
    montant = None
    try:
        if infos.get("montant") not in (None, ""):
            montant = float(infos["montant"])
    except Exception:
        montant = None

    lang = infos.get("lang") or None

    return {
        "ok": True,
        "texte": texte,
        "magasin": magasin,
        "montant": montant,
        "date": date,
        "lang": lang,
        "engine": "google",
    }


def _ocr_fallback_paddle(path_fichier: str) -> Dict[str, Any]:
    """
    Fallback local minimal (squelette).
    À implémenter avec PaddleOCR (ou autre) lors du câblage réel.
    """
    if not _have_paddle:
        return {"ok": False, "texte": "", "magasin": None, "montant": None, "date": None, "lang": None, "engine": "paddle"}

    # TODO: charger fichier, lancer OCR, heuristiques simples pour montant/date/magasin
    # Placeholder neutre :
    return {
        "ok": True,
        "texte": "",
        "magasin": None,
        "montant": None,
        "date": None,
        "lang": None,
        "engine": "paddle",
    }

