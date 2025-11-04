# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier (Services)
#   Fichier     : services/ocr_brut.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — B2 OCR brut & traduction multi-format
#   Version     : v1.0
#   Créé le     : 01-11-2025 🕓 09h45 (Europe/Madrid)
#   Description : Squelette OCR brut :
#                 - analyser_fichier_ocr(path_fichier, source)
#                 - extraire_donnees_brutes(image_bytes, fmt)
#                 - detecter_langue_et_traduire(texte, target_lang)
#                 Soft-fail, sans dépendances fortes (branché plus tard).
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\services\ocr_brut.py
# ====================================================

from __future__ import annotations
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


def analyser_fichier_ocr(path_fichier: str, source: str = "ocr") -> Dict[str, Any]:
    """
    Point d'entrée B2 : prend un fichier (PDF/JPG/PNG) et renvoie un dict brut.
    Retour attendu (exemple):
      {
        "ok": True/False,
        "source": "ocr" | "mail" | "whatsapp_photo" | ...,
        "text_raw": "texte OCR brut",
        "lang": "fr" | "es" | "en" | "xx",
        "meta": {"pages": 1, "fmt": "pdf"},
      }
    """
    try:
        # Placeholder d'extraction (DOC AI / fallback à brancher ensuite)
        with open(path_fichier, "rb") as f:
            data = f.read()

        # Détermine format basique via extension
        fmt = path_fichier.rsplit(".", 1)[-1].lower() if "." in path_fichier else "bin"

        # Extraction OCR brute (implémentation réelle à venir)
        ocr = extraire_donnees_brutes(data, fmt=fmt)

        # Détection langue + (future) traduction éventuelle
        lang_info = detecter_langue_et_traduire(ocr.get("text_raw", "") or "", target_lang="fr")

        return {
            "ok": True,
            "source": source,
            "text_raw": ocr.get("text_raw", ""),
            "lang": lang_info.get("lang", "xx"),
            "meta": {"pages": ocr.get("pages", 0), "fmt": fmt},
        }
    except Exception as e:
        logger.warning("[B2] analyser_fichier_ocr soft-fail: %s", e, exc_info=True)
        return {"ok": False, "source": source, "text_raw": "", "lang": "xx", "meta": {}}


def extraire_donnees_brutes(image_bytes: bytes, fmt: str = "pdf") -> Dict[str, Any]:
    """
    Squelette d'extraction OCR brute (sans dépendances fortes).
    À remplacer par :
      - google_services.document_ai (prioritaire)
      - fallback local (ex: PaddleOCR), si nécessaire.
    """
    try:
        # TODO: brancher parse_invoice / Document AI pour PDF/JPG/PNG
        # Ici, on renvoie une structure minimale.
        return {
            "text_raw": "",  # texte OCR brut (à remplir plus tard)
            "pages": 0,
        }
    except Exception as e:
        logger.warning("[B2] extraire_donnees_brutes soft-fail: %s", e, exc_info=True)
        return {"text_raw": "", "pages": 0}


def detecter_langue_et_traduire(texte: str, target_lang: str = "fr") -> Dict[str, Any]:
    """
    Détection de langue et éventuelle traduction (placeholder).
    Ne traduit pas si langue source == cible (règle définie plus tard).
    """
    try:
        # TODO: brancher google_services.translate_api (détection + traduction)
        # Squelette neutre : renvoie la langue inconnue et pas de traduction.
        return {
            "lang": "xx",
            "translated": False,
            "text_out": texte,
        }
    except Exception as e:
        logger.warning("[B2] detecter_langue_et_traduire soft-fail: %s", e, exc_info=True)
        return {"lang": "xx", "translated": False, "text_out": texte}
