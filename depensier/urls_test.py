# ====================================================
#   Projet      : LancriGroup
#   Module      : Core (URLS Central)
#   Fichier     : urls.py
#   Auteur      : Guy (MAJ Nathalie)
#   Ticket      : 3.4.3 V3 — Routage canonique Dépensier
#   Version     : v1.3
#   Créé le     : 01-09-2025 16:45
#   Dernière modif : 18-10-2025 19:15 (Europe/Paris)
#   Description : Publication des routes centrales (dashboard, projects,
#                 gestion_docs, finances, compta) + Dépensier V3 canoniques
#                 sous /s/<slug>/depensier/... (sans préfixe au include)
#
#   Chemin associé :
#       C:\Users\Guy\LancriGroup\LancriGroup\urls.py
# ====================================================

from django.contrib import admin
from django.urls import path, include
from societes.views import documents_placeholder

urlpatterns = [
    # Tableau de bord principal
    path("", include("dashboard.urls")),
    path("admin/", admin.site.urls),

    # Modules généraux
    path("projects/", include("projects.urls")),
    path("gestion_docs/", include("gestion_docs.urls")),
    path("finances/", include("finances.urls")),

    # ✅ Publication du module Dépensier (V3 canoniques : /s/<slug>/depensier/…)
    #    IMPORTANT : pas de préfixe "depensier/" ici.
    path("", include(("depensier.urls", "depensier"), namespace="depensier")),

    # ✅ Publication du module Compta (namespacé)
    path("compta/", include(("compta.urls", "compta"), namespace="compta")),

    # Routes sociétés et documents
    path("s/<slug:societe_slug>/", include("societes.urls")),
    path("s/<slug:societe_slug>/documents/", documents_placeholder, name="documents"),
]
