# ====================================================
#   Projet      : LancriGroup
#   Module      : Sociétés
#   Fichier     : urls.py
#   Auteur      : Guy
#   Ticket      : 3.4.5 — Correction `NoReverseMatch` (societe namespace)
#   Version     : v1.5
#   Créé le     : 20-09-2025 19:30 (Europe/Paris)
#   Dernière modif : 21-10-2025 08H00 (Europe/Madrid)
#   Description : Routage des vues Société (home, modules, compta, dépensier, etc.)
#                 Correction NoReverseMatch / namespace "societes" (v1.5)
#   Chemin      : C:\Users\Guy\LancriGroup\societes\urls.py
# ====================================================
# Changelog v1.5 (21-10-2025, Ticket 3.4.5)
# - Fix: app_name passé de "vistia" à "societes" pour corriger NoReverseMatch.
#
# Sauvegarde préalable demandée : v1.4_old (avant modification)
#
# [diff]
# - app_name = "vistia"
# + app_name = "societes"

from django.urls import path, include
from . import views

app_name = "societes"

urlpatterns = [
    # Alias pour compatibilité vistia:home
    path("", views.home, name="home"),
    path("", views.home, name="societe_home"),

    # Modules Vistia
    path("modules/", views.modules_home, name="modules"),
    path("saisie-personnes/", views.saisie_personnes_home, name="saisie_personnes"),
    path("annonces/", views.annonces_home, name="annonces"),
    path("lunettes/", views.lunettes_home, name="lunettes"),
    path("special/", views.special_home, name="special"),

    # ✅ Compta (namespace corrigé)
    path("compta/", include(("compta.urls", "compta"), namespace="compta")),

    # Dépensier
    path("depensier/", include("depensier.urls")),

    # Contacts
    path("contacts/", include("contacts.urls")),
]
