# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : apps.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — B4 Journalisation auto (open/close)
#   Version     : v1.0
#   Créé le     : 30-10-2025
#   Dernière modif : 30-10-2025 🕓 18h55
#   Description : Activation automatique du module signals.py
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\apps.py
# ====================================================

from django.apps import AppConfig

class DepensierConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "depensier"

    def ready(self):
        # Import dynamique du module de signaux
        from . import signals  # noqa
