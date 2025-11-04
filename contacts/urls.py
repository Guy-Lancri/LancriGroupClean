
# ========= ** URLS CONTACT ** =========
#                DATE CREE LE 21-09-2025
#                18H00
# ======================================

from django.urls import path
from . import views

app_name = "contacts"

urlpatterns = [
    path("", views.home, name="contacts_home"),
]

