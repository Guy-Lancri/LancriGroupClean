# ====================================================
#   Projet      : LancriGroup
#   Module      : Dashboard
#   Fichier     : views.py
#   Auteur      : Guy
#   Ticket      : 3.4.5 / TDB Dépensier (Mode “Site en construction”)
#   Version     : v1.5
#   Créé le     : 15-09-2025
#   Dernière modif : 01-11-2025 19h30 (Europe/Madrid)
#   Description : Vues du tableau de bord (home + escalator + placeholder)
#                 + redirection tuile Dépensier (OK avec routes /<slug>/liste/)
# ====================================================

from django.shortcuts import render, redirect
from django.http import HttpResponse


# Accueil Holding : fournit SOCIETE_SLUG au template
def dashboard_home(request):
    societe = getattr(request.user, "societe", None)
    societe_slug = getattr(societe, "slug", None) or "vistia"
    return render(request, "dashboard/home.html", {"SOCIETE_SLUG": societe_slug})


# ====================================================
#   Ticket : 3.4.6 / Tuile Dépensier → Dépensier
#   NOTE   : Les routes Dépensier sont à la racine :
#            /<slug>/        (home)
#            /<slug>/liste/  (liste)
# ====================================================
def goto_depensier(request):
    societe = getattr(request.user, "societe", None)
    societe_slug = getattr(societe, "slug", None) or "vistia"
    # Redirige directement vers la liste Dépensier
    return redirect(f"/{societe_slug}/liste/")


# Escalator : actions légères
def escalator_close(request):
    return HttpResponse(status=204)


def escalator_trigger(request):
    return HttpResponse(status=204)


# ====================================================
#   Ticket : 3.4.5 / Mode “Site en construction”
# ====================================================
def module_placeholder(request):
    return render(request, "dashboard/placeholder.html")


def linguamigo_placeholder(request):
    """Stub d’entrée LinguAmigo (LA) — pas d’app métier encore."""
    return render(request, "dashboard/linguamigo_placeholder.html")
