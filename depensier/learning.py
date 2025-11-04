# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : learning.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — V6 / “Mémoire” auto catégories (factures non traitées)
#   Version     : v1.0
#   Créé le     : 30-10-2025
#   Dernière modif : 30-10-2025 🕓 19h25 (Europe/Madrid)
#   Description :
#       Petit moteur d’apprentissage SANS DB (persistance JSON) :
#         - suggestion_categorie(nom_magasin, ocr_text=None) -> (categorie, score, source)
#         - enregistrer_feedback(nom_magasin, categorie_validee)
#       Sources de vérité (dans cet ordre) :
#         1) Règles fixes (categorisation.py)  -> source="mapping"
#         2) Mémoire JSON des validations       -> source="memoire"
#         3) Heuristiques simples sur texte     -> source="heuristic"
#       NB : On n’ajoute AUCUNE dépendance ni migration ici (1 fichier à la fois).
# ====================================================

from __future__ import annotations

from pathlib import Path
import json
import os
import re
import unicodedata
from typing import Dict, Tuple, Optional

# ---------- Emplacement mémoire JSON (créé si manquant) ----------
# Par défaut : <BASE_DIR>/media/learning/cat_memory.json
try:
    from django.conf import settings
    BASE_DIR = Path(getattr(settings, "BASE_DIR", Path(__file__).resolve().parents[2]))
except Exception:
    BASE_DIR = Path(__file__).resolve().parents[2]

LEARNING_DIR = BASE_DIR / "media" / "learning"
LEARNING_DIR.mkdir(parents=True, exist_ok=True)
MEMO_FILE = LEARNING_DIR / "cat_memory.json"


# ---------- Utils ----------
def _strip_accents(s: str) -> str:
    if not s:
        return ""
    return "".join(
        c for c in unicodedata.normalize("NFD", s)
        if unicodedata.category(c) != "Mn"
    )

def _norm_key(s: str) -> str:
    """
    Normalise le nom magasin pour clé mémoire :
    - lowercase, trim, sans accents, sans ponctuation multiple
    """
    s = (s or "").strip().lower()
    s = _strip_accents(s)
    s = re.sub(r"[^a-z0-9\s\.-]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def _load_memory() -> Dict[str, Dict[str, int]]:
    if not MEMO_FILE.exists():
        return {}
    try:
        with open(MEMO_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # { "bricofonsa s l": {"Sanitaire": 3, "Bricolage": 1}, ... }
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}

def _save_memory(data: Dict[str, Dict[str, int]]) -> None:
    tmp = MEMO_FILE.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, MEMO_FILE)


# ---------- Heuristiques simples (fallback) ----------
_HEURO_MAP = [
    (r"\b(hotel|hostal|ibis|nh|motel|resort)\b",          "Hôtellerie"),
    (r"\b(repsol|cepsa|shell|bp|total)\b",               "Carburant"),
    (r"\b(brico|leroy|castorama|mr ?bricolage)\b",       "Bricolage"),
    (r"\b(hiper|mercadona|carrefour|alcampo|lidl|aldi)\b","Alimentation"),
    (r"\b(media ?markt|fnac|boulanger|darty)\b",         "Électroménager"),
    (r"\b(pharmacie|farmacia|parapharm)\b",              "Santé"),
    (r"\b(pneu|norauto|speedy|feu ?vert|euromaster)\b",  "Automobile"),
]

def _heuristic_from_text(text: str) -> Optional[str]:
    t = _norm_key(text)
    for pattern, cat in _HEURO_MAP:
        if re.search(pattern, t):
            return cat
    return None


# ---------- API publique ----------
def suggestion_categorie(nom_magasin: str, ocr_text: Optional[str] = None) -> Tuple[Optional[str], float, str]:
    """
    Retourne (categorie, score, source)
      - categorie : str ou None
      - score     : 0.0..1.0 (confiance)
      - source    : "mapping" | "memoire" | "heuristic" | "none"
    Ordre :
      1) categorisation.py (mapping)
      2) mémoire JSON (votes)
      3) heuristique texte OCR
    """
    # 1) Règles fixes (si dispo)
    try:
        from .categorisation import get_categorie_automatique
        cat = get_categorie_automatique(nom_magasin or "")
        if cat:
            return cat, 0.95, "mapping"
    except Exception:
        pass

    # 2) Mémoire (votes)
    mem = _load_memory()
    key = _norm_key(nom_magasin)
    if key in mem and mem[key]:
        # choix majoritaire
        votes = mem[key]
        total = max(sum(votes.values()), 1)
        cat_major = max(votes.items(), key=lambda kv: kv[1])[0]
        score = votes[cat_major] / total
        # petite bonification si > 3 confirmations
        if total >= 3 and score >= 0.6:
            score = min(1.0, score + 0.15)
        return cat_major, float(round(score, 2)), "memoire"

    # 3) Heuristique brute sur texte OCR (si fourni)
    if ocr_text:
        cat_h = _heuristic_from_text(ocr_text)
        if cat_h:
            return cat_h, 0.6, "heuristic"

    return None, 0.0, "none"


def enregistrer_feedback(nom_magasin: str, categorie_validee: str) -> None:
    """
    Enregistre le choix final de l'utilisateur (apprentissage).
    Incrémente un compteur par (magasin_normalisé -> catégorie).
    """
    if not nom_magasin or not categorie_validee:
        return
    mem = _load_memory()
    key = _norm_key(nom_magasin)
    votes = mem.get(key, {})
    votes[categorie_validee] = int(votes.get(categorie_validee, 0)) + 1
    mem[key] = votes
    _save_memory(mem)


# ---------- Exemples d’usage (docstring) ----------
"""
# Dans views.py (après OCR) — proposition auto :
from .learning import suggestion_categorie, enregistrer_feedback

cat, score, src = suggestion_categorie(nom_magasin, ocr_text=infos.get("raw_text"))
if cat and score >= 0.80:
    # auto-préremplissage direct
    dep.categorie = Categorie.objects.get_or_create(nom=cat)[0]
    changed_fields.append("categorie")
else:
    # optionnel : marquer “à valider” dans un champ temporaire
    pass

# Quand l’utilisateur corrige/valide manuellement :
enregistrer_feedback(nom_magasin, categorie_validee)
"""
