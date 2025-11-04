# ====================================================
#   Projet      : LancriGroup
#   Module      : google_services
#   Fichier     : translate_api.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — OCR / Catégories / Paiements
#   Version     : v1.0
#   Créé le     : 30-10-2025
#   Dernière modif : 30-10-2025 🕓 12h30 (Europe/Paris)
#   Description : Interface Google Translate API (traduction des textes OCR)
# ====================================================
#  Placeholder Google Translate (désactivé pour tests)
# ====================================================

def traduire_texte(texte: str, langue_cible: str = "fr") -> str:
    """
    Simulation : renvoie le texte original précédé de [TRAD FAKE].
    """
    return f"[TRAD FAKE → {langue_cible.upper()}] {texte}"
