# ====================================================
#   Projet      : LancriGroup
#   Module      : Core (URLS Central)
#   Fichier     : urls.py
#   Auteur      : Guy
#   Ticket      : 3.4.6 / Icônes escalator & escalier TDB Compta
#   Version     : v1.2
#   Créé le     : 01-09-2025 16:45
#   Dernière modif : 10-10-2025 11H10 (Europe/Paris)
#   Description : Inclusion des routes centrales (dashboard, depensier, compta, etc.)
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

    # ✅ Publication du module Dépensier (namespacé)
    path("depensier/", include(("depensier.urls", "depensier"), namespace="depensier")),

    # ✅ Publication du module Compta (namespacé)
    path("compta/", include(("compta.urls", "compta"), namespace="compta")),

    # Routes sociétés et documents
    path("s/<slug:societe_slug>/", include("societes.urls")),
    path("s/<slug:societe_slug>/documents/", documents_placeholder, name="documents"),
]
