# ====================================================
#   Projet      : LancriGroup
#   Module      : Config (racine)
#   Fichier     : urls.py
#   Auteur      : Guy
#   Ticket      : 3.4.5 / TDB Dépensier (fond + tuiles)
#   Version     : v1.2
#   Créé le     : 30-09-2025
#   Dernière modif : 03-10-2025 (Europe/Paris)
#   Description : Routes principales du projet
#                 - Route racine vers dashboard/home.html
#                 - Inclut le module Dépensier sous /s/<societe_slug>/depensier/
# ====================================================

from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path("admin/", admin.site.urls),

    # Tableau de bord Holding (racine)
    path("", TemplateView.as_view(template_name="dashboard/home.html"), name="dashboard_home"),

    # Dépensier (préfixe avec societe_slug)
    path("s/<slug:societe_slug>/depensier/", include("depensier.urls")),
]
