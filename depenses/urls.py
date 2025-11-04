# ========= ** URLS - DEPENSES ** =========
# Date : 26-09-2025
# Dernière modification : 26/09/2025 17h00
# ========================================

from django.urls import path
from .views import DepenseCreateView, DepenseListView

app_name = "depenses"

urlpatterns = [
    path("nouveau/", DepenseCreateView.as_view(), name="depense_create"),
    path("", DepenseListView.as_view(), name="depense_list"),
]
