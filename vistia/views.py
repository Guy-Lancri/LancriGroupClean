


# ========= ** VUES VISTIA ** =========
# Création : 17-09-2025 06:45
# Mise à jour : 17-09-2025 08:40 (fix return outside function)
# ====================================

from django.http import HttpResponse
from django.shortcuts import render

def home(request):
    # Rend le template: C:\Users\Guy\LancriGroup\vistia\templates\vistia\home.html
    return render(request, "vistia/home.html")

def documents_home(request):
    return HttpResponse("Vistia – Documents OK")

def annonces_home(request):
    return HttpResponse("Vistia – Annonces OK")

def lunettes_home(request):
    return HttpResponse("Vistia – Lunettes connectées OK")

def special_home(request):
    return HttpResponse("Vistia – Tuile spécifique (inactive si non configurée) OK")
