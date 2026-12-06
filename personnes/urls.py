from django.urls import path
from . import views

urlpatterns = [
    path("", views.personnes_list, name="personnes_list"),
    path("fiche/", views.fiche_saisie, name="fiche_saisie"),
    path("nouveau/", views.personne_create, name="personne_create"),
    path("edit/<int:pk>/", views.personne_edit, name="personne_edit"),
    path("edit/<int:pk>/journal/", views.personne_journal_la, name="personne_journal_la"),
    path("edit/<int:pk>/cahier/", views.personne_cahier_la, name="personne_cahier_la"),
    path("edit/<int:pk>/entretien/", views.personne_entretien_la, name="personne_entretien_la"),
    path(
        "edit/<int:pk>/conversation/",
        views.personne_conversation_la,
        name="personne_conversation_la",
    ),
    path(
        "edit/<int:pk>/seance/demarrer/",
        views.personne_seance_demarrer_la,
        name="personne_seance_demarrer_la",
    ),
    path(
        "edit/<int:pk>/seance/<int:seance_id>/observations/",
        views.personne_seance_obs_la,
        name="personne_seance_obs_la",
    ),
    path(
        "edit/<int:pk>/seance/<int:seance_id>/essai-oral/",
        views.personne_seance_essai_oral_la,
        name="personne_seance_essai_oral_la",
    ),
    path("toggle/<int:pk>/", views.personne_toggle_statut, name="personne_toggle_statut"),
    path("pays/<int:pk>/", views.pays_identification, name="pays_identification"),
]
