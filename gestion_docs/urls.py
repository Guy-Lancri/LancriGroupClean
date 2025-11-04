
# ========= ** URLS GESTION_DOC LancriGroup ** =========
# Date : 04-09-2025
# Heure : 06h15

# ========= ** URLS GESTION_DOC LancriGroup ** =========


from django.urls import path
from . import views

urlpatterns = [
    path('', views.documents_home, name='documents_home'),
]
