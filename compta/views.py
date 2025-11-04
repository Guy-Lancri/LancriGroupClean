# ====================================================
#   Projet      : LancriGroup
#   Module      : Compta
#   Fichier     : views.py
#   Auteur      : Guy
#   Ticket      : 3.4.6 / Icônes escalator & escalier TDB Compta
#   Version     : v1.2  (TEMP: login_required désactivé pour tests locaux)
#   Créé le     : 10-10-2025 10H15 (Europe/Paris)
#   Dernière modif : 25-10-2025  07h15 (Europe/Madrid)
#   Description : Vue principale du TDB Compta (structure v3.9 uniforme)
#
#   Chemin associé :
#       C:\Users\Guy\LancriGroup\compta\views.py
# ====================================================

from django.shortcuts import render
from django.contrib.auth.decorators import login_required

# ====================================================
#   Vue : Tableau de bord Compta
#   NOTE SÉCURITÉ : @login_required est désactivé TEMPORAIREMENT
#   ==> À réactiver avant toute mise en ligne.
# ====================================================
# @login_required   # <-- Désactivé pour tests locaux
def home(request, societe_slug):
    """
    Affiche le tableau de bord Compta (niveau 2 sous Vistia)
    - Hérite de base.html
    - Escalier -> vistia:home / Escalator -> lancrigroup:home
    - Fond dynamique THEME.background
    """
    ctx = {"SOCIETE_SLUG": societe_slug}
    return render(request, "compta/home.html", ctx)
