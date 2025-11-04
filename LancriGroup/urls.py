# ====================================================
#   Projet      : LancriGroup
#   Module      : Core (URLS Central)
#   Fichier     : urls.py
#   Auteur      : Guy (MAJ Nathalie)
#   Ticket      : 3.4.5 — Correction `NoReverseMatch` (societe namespace)
#   Version     : v2.4
#   Créé le     : 20-09-2025 03h40
#   Dernière modif : 21-10-2025 08H10 (Europe/Madrid)
#   Description : Inclusion des routes centrales (dashboard, projets, docs, finances)
#                 + Correction namespace "societes"
#   Chemin : C:\Users\Guy\LancriGroup\LancriGroup\urls.py
# ====================================================
# Changelog v2.4 (21-10-2025, Ticket 3.4.5)
# - Fix namespace final : "vistia" → "societes" pour cohérence avec app_name.
# - Sauvegarde préalable demandée : v2.3_old.
#
# [diff]
# - path("s/<slug:societe_slug>/", include(("societes.urls", "vistia"), namespace="vistia")),
# + path("s/<slug:societe_slug>/", include(("societes.urls", "societes"), namespace="societes")),

from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from contacts.views import home as contacts_home
from societes.views import documents_home
from dashboard.views import goto_depensier  # ✅ ajout 3.4.6

urlpatterns = [
    # Racine -> Dashboard principal
    path("", RedirectView.as_view(url="/dashboard/", permanent=False)),

    # Apps principales
    path("dashboard/", include(("dashboard.urls", "dashboard"), namespace="dashboard")),
    path("admin/", admin.site.urls),
    path("projects/", include("projects.urls")),
    path("gestion_docs/", include("gestion_docs.urls")),
    path("finances/", include("finances.urls")),

    # ✅ Dépensier V3 (canonique)
    path("", include(("depensier.urls", "depensier"), namespace="depensier")),

    # ✅ Redirection tuile Dépensier (TDB Holding)
    path("goto/depensier/", goto_depensier, name="goto_depensier"),

    # Sociétés (multi-sociétés)
    path("vistia/", RedirectView.as_view(url="/s/vistia/", permanent=False)),
    path("s/<slug:societe_slug>/contacts/", contacts_home, name="contacts_home"),
    path("s/<slug:societe_slug>/documents/", documents_home, name="documents"),
    path("s/<slug:societe_slug>/", include(("societes.urls", "societes"), namespace="societes")),

    # Auth
    path("accounts/", include("django.contrib.auth.urls")),
]
