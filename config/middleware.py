# ====================================================
#   Projet      : LancriGroup
#   Module      : Config (racine)
#   Fichier     : middleware.py
#   Auteur      : Guy
#   Ticket      : 3.4.2 / SECURITE
#   Version     : v1.2
#   Dernière modif : 30-09-2025 08:15
#   Description : Middleware DevAutoLogin (mode travail)
# ====================================================

from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.models import User

class DevAutoLoginMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(settings, "DEV_AUTOLOGIN", False) and not request.user.is_authenticated:
            user = User.objects.filter(is_superuser=True).first()
            if user:
                login(request, user)
        return self.get_response(request)
