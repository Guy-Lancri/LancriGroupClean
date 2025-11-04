# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : urls.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.3 - Routes simples (préfixe ajouté ailleurs)
#   Version     : v2.2
#   Créé le     : 16-10-2025
#   Dernière modif : 16-10-2025 09H50 (Europe/Madrid) 🕓
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\urls.py
# ====================================================

from django.urls import path
from . import views

app_name = "depensier"

urlpatterns = [
    path("liste/", views.depense_list_view, name="list"),
    path("ajouter/", views.depense_create_view, name="create"),
    path("ajuster/<int:pk>/", views.depense_ajustement_create_view, name="ajustement"),
]
