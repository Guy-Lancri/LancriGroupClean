# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : categorisation.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — D3 Catégorisation automatique OCR
#   Version     : v1.0
#   Créé le     : 30-10-2025
#   Dernière modif : 30-10-2025 🕓 18h45
#   Description : Mapping OCR → Catégories automatiques
#                 (nom de magasin → nom de catégorie)
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\categorisation.py
# ====================================================

def get_categorie_automatique(nom_magasin: str) -> str | None:
    """
    Retourne une catégorie selon le nom du magasin détecté par l’OCR.
    Exemple : 'Carrefour' → 'Alimentation'
    """

    if not nom_magasin:
        return None

    nom = nom_magasin.lower().strip()

    # ====== Table d’équivalences OCR ======
    mapping = {
        # --- Alimentation / supermarché
        "carrefour": "Alimentation",
        "mercadona": "Alimentation",
        "intermarché": "Alimentation",
        "leclerc": "Alimentation",
        "lidl": "Alimentation",
        "aldi": "Alimentation",
        "dia": "Alimentation",
        "super u": "Alimentation",
        "hyper u": "Alimentation",
        "casino": "Alimentation",
        "spar": "Alimentation",

        # --- Bricolage / matériaux
        "bricomart": "Bricolage",
        "leroy merlin": "Bricolage",
        "bricoman": "Bricolage",
        "brico depot": "Bricolage",
        "mr bricolage": "Bricolage",

        # --- Automobile
        "norauto": "Automobile",
        "feu vert": "Automobile",
        "speedy": "Automobile",
        "motrio": "Automobile",
        "euromaster": "Automobile",

        # --- Électroménager / High-tech
        "media markt": "Électroménager",
        "darty": "Électroménager",
        "fnac": "Électroménager",
        "boulanger": "Électroménager",

        # --- Restauration
        "mcdonald": "Restauration",
        "burger king": "Restauration",
        "dominos": "Restauration",
        "telepizza": "Restauration",
        "restaurante": "Restauration",
        "cafeteria": "Restauration",

        # --- Santé / pharmacie
        "pharmacie": "Santé",
        "farmacia": "Santé",

        # --- Transport / essence
        "repsol": "Carburant",
        "cepsa": "Carburant",
        "shell": "Carburant",
        "total": "Carburant",
        "bp": "Carburant",

        # --- Divers
        "ikea": "Maison",
        "amazon": "Achat en ligne",
        "zara": "Vêtements",
        "decathlon": "Sport",
        "h&m": "Vêtements",
        # --- Bricolage / sanitaires
        "bricofonsa": "Sanitaire",
        "bricofonsa s.l.": "Sanitaire",

        # --- Hôtellerie / hébergement
        "ibis styles": "Hôtellerie",
        "ibis": "Hôtellerie",

        # --- Alimentaire (supermarché)
        "hiperber": "Alimentation",
        "h. novelda ii hiperber": "Alimentation",

    }

    for motcle, cat in mapping.items():
        if motcle in nom:
            return cat

    # Aucun mot trouvé
    return None
