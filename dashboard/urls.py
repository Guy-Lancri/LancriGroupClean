# ====================================================
#   Projet      : LancriGroup
#   Module      : Dashboard
#   Fichier     : urls.py
#   Auteur      : Guy
#   Ticket      : 3.4.6 / Tuile Dépensier → Dépensier
#   Version     : v2.5
#   Créé le     : 27-08-2025 09h30
#   Dernière modif : 13-10-2025 06h35 (Europe/Paris)
#   Description : URLs Dashboard (namespace 'dashboard')
#                 + route goto_depensier
#   Chemin      : C:\Users\Guy\LancriGroup\dashboard\urls.py
# ====================================================

from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.dashboard_home, name="dashboard_home"),  # ✅ TDB principal
    path("holding/", views.dashboard_home, name="holding_home"),  # ✅ alias TDB Holding
    path("goto/depensier/", views.goto_depensier, name="goto_depensier"),  # ✅ ajout 3.4.6
    path("escalator/close/", views.escalator_close, name="escalator_close"),
    path("escalator/trigger/", views.escalator_trigger, name="escalator_trigger"),
    path("placeholder/", views.module_placeholder, name="module_placeholder"),  # ✅ route durable
    path("linguamigo/", views.linguamigo_placeholder, name="linguamigo_placeholder"),  # stub LA
]
