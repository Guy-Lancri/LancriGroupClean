


# ========= ** URLS VISTIA ** =========
# Création le 17-09-2025 à 06h30
# ====================================

from django.urls import path
from . import views

app_name = "vistia"

urlpatterns = [
    path("", views.home, name="home"),
    path("documents/", views.documents_home, name="documents"),
    path("annonces/", views.annonces_home, name="annonces"),
    path("lunettes/", views.lunettes_home, name="lunettes"),
    path("special/", views.special_home, name="special"),
]
