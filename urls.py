# ====================================================
#   Projet      : LancriGroup
#   Module      : Core (URLS Central)
#   Fichier     : urls.py
#   Auteur      : Guy
#   Ticket      : 3.4.6 / Icônes escalator & escalier TDB Compta
#   Version     : v1.2
#   Créé le     : 01-09-2025 16:45
#   Dernière modif : 08-11-2025 
#   Description : Inclusion des routes centrales (dashboard, depensier, compta, etc.)
#
#   Chemin associé :
#       C:\Users\Guy\LancriGroup\LancriGroup\urls.py
# ====================================================

from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    # Racine -> Dashboard principal
    path("", RedirectView.as_view(url="/dashboard/", permanent=False)),
    path("personnes/", include("personnes.urls")),

    # Apps principales
    path("dashboard/", include(("dashboard.urls", "dashboard"), namespace="dashboard")),
    path("depensier/", include("depensier.urls")),   # ✅ /depensier/pwa/ etc.
    path("s/", include(("societes.urls", "societes"), namespace="societes")),
    path("admin/", admin.site.urls),

    # Auth
    path("accounts/", include("django.contrib.auth.urls")),
]

