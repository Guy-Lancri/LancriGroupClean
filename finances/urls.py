
# ========= ** FINANCES URL Lancrigroup ** =========
# Date : 01-09-2025
# Heure : 06h45


# ============================================

from django.urls import path
from . import views

urlpatterns = [
    path("", views.finances_home, name="finances_home"),
]
