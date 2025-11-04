

# ========= ** URLS PROJET Lancrigroup ** =========
# Date : 01-09-2025
# Heure : 16h45


# ============================================


from django.urls import path
from . import views

urlpatterns = [
    path('', views.projects_home, name='projects_home'),
]
