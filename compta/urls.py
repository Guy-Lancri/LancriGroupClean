# ====================================================
#   Projet      : LancriGroup
#   Module      : Compta
#   Fichier     : urls.py
#   Auteur      : Guy
#   Ticket      : 3.4.6 / Icônes escalator & escalier TDB Compta
#   Version     : v1.2
#   Créé le     : 10-10-2025 10H55 (Europe/Paris)
#   Dernière modif : 11-10-2025 03:30 (Europe/Paris)
#   Description : Routage principal du module Compta (corrigé — intégration via sociétés)
#
#   Chemin associé :
#       C:\Users\Guy\LancriGroup\compta\urls.py
# ====================================================

from django.urls import path
from . import views

app_name = "compta"

urlpatterns = [
    # Tableau de bord Compta (appelé depuis /s/<societe_slug>/compta/)
    path("", views.home, name="home"),
]
