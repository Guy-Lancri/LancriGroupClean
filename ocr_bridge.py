# ====================================================
#   Projet      : LancriGroup
#   Module      : Dépensier
#   Fichier     : ocr_bridge.py
#   Auteur      : Nathalie (pour Guy / Bernard)
#   Ticket      : C1 — Intégration OCR → Dépensier
#   Version     : v1.0
#   Créé le     : 03-11-2025 07h35 (Europe/Madrid) 🕓
#   Dernière modif : 03-11-2025 07h35 (Europe/Madrid) 🕓
#   Description : Pont minimal entre résultats OCR et création de dépense
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\ocr_bridge.py
# ====================================================

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime

# -----------------------------------------------------------------------------
# Données OCR normalisées (entrée)
# -----------------------------------------------------------------------------
@dataclass
class OCRPayload:
    amount: Optional[str]          # ex: "123,45 €" ou "123.45"
    date: Optional[str]            # ex: "14/05/2025" ou "2025-05-14"
    store: Optional[str]           # ex: "Carrefour"
    category: Optional[str] = None # optionnel
    language: Optional[str] = None # "FR","ES",...
    societe_slug: Optional[str] = None
    numero_interne: Optional[str] = None
    devise: Optional[str] = None   # ex: "EUR"

# -----------------------------------------------------------------------------
# Sortie standard après création
# -----------------------------------------------------------------------------
@dataclass
class CreatedExpense:
    ok: bool
    expense_id: Optional[str]
    mois: Optional[int]
    annee: Optional[int]

# -----------------------------------------------------------------------------
# Normalisation simple
# -----------------------------------------------------------------------------
def _parse_date(d: Optional[str]) -> Optional[datetime]:
    if not d:
        return None
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(d, fmt)
        except Exception:
            pass
    return None

def _parse_amount(a: Optional[str]) -> Optional[float]:
    if not a:
        return None
    s = str(a).replace("€", "").replace(" ", "")
    # transforme "123,45" → "123.45"
    s = s.replace(",", ".")
    try:
        return float(s)
    except Exception:
        return None

# -----------------------------------------------------------------------------
# Création (stub : à raccorder au modèle Dépensier)
# -----------------------------------------------------------------------------
def create_depense_from_ocr(ocr: OCRPayload) -> CreatedExpense:
    """
    Crée une dépense à partir des champs OCR normalisés.
    Retourne un identifiant logique et le mois/année pour rafraîchissement liste.
    """
    dt = _parse_date(ocr.date)
    amount = _parse_amount(ocr.amount)

    # --- SECTION À RACCORDER AU MODELE DÉPENSIER ---
    # Exemple indicatif (à implémenter dans le projet réel) :
    #   1. trouver/créer magasin (ocr.store)
    #   2. trouver catégorie (ocr.category) si fournie
    #   3. créer Dépense(date=dt, montant=amount, magasin=..., categorie=..., numero_interne=..., devise=...)
    #   4. récupérer l’ID créé (ex: d.pk ou numéro interne)
    #
    # Ici, on renvoie un ID logique placeholder.
    expense_id = None
    if dt and amount is not None:
        expense_id = "DEP-AUTO"  # placeholder
        mois = dt.month
        annee = dt.year
        return CreatedExpense(ok=True, expense_id=expense_id, mois=mois, annee=annee)

    return CreatedExpense(ok=False, expense_id=None, mois=None, annee=None)

# -----------------------------------------------------------------------------
# Adaptateur direct depuis dict (commodité)
# -----------------------------------------------------------------------------
def create_depense_from_dict(data: Dict[str, Any]) -> CreatedExpense:
    payload = OCRPayload(
        amount=data.get("amount"),
        date=data.get("date"),
        store=data.get("store"),
        category=data.get("category"),
        language=data.get("language"),
        societe_slug=data.get("societe_slug"),
        numero_interne=data.get("numero_interne"),
        devise=data.get("devise"),
    )
    return create_depense_from_ocr(payload)
