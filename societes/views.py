# ====================================================
#   Projet      : LancriGroup
#   Module      : Sociétés
#   Fichier     : views.py
#   Auteur      : Guy
#   Ticket      : 3.4.5 / TDB Dépensier (fond + tuiles)
#   Version     : v1.3
#   Créé le     : 20-09-2025 19:30 (Europe/Paris)
#   Dernière modif : 04-10-2025 08H35 (Europe/Paris)
#   Description : Vues des pages Société (home, modules, compta, dépensier, etc.)
#                 ⚠️ Aucune modification métier dans cette version (annotations uniquement)
#   Vérifier pour 04-10-2025 08H35 (Europe/Paris)
# ====================================================


from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from .models import Societe
from django.template import loader, TemplateDoesNotExist  # <-- AJOUT

# --- Helper contexte (Tuile Privée 3.3) ---
def _ctx(request, societe):
    return {
        "societe": societe,
        "LOGO": societe.logo_path,
        "THEME": societe.theme_json,
        "SHOW_PRIVATE_TILE": bool(getattr(request, "user", None) and request.user.is_authenticated),
        "USER": getattr(request, "user", None),
    }

# Page d’accueil d’une société
def home(request, societe_slug):
    societe = get_object_or_404(Societe, slug=societe_slug, actif=True)
    return render(request, f"{societe.slug}/home.html", _ctx(request, societe))

# ========= Documents =========
def documents_home(request, societe_slug):
    societe = get_object_or_404(Societe, slug=societe_slug, actif=True)
    return render(request, "documents/home.html", _ctx(request, societe))

# ========= Placeholder (sécurité) =========
def documents_placeholder(request, societe_slug):
    societe = get_object_or_404(Societe, slug=societe_slug, actif=True)
    return render(request, "vistia/clients.html", _ctx(request, societe))

# ========= Modules Vistia =========
def modules_home(request, societe_slug):
    societe = get_object_or_404(Societe, slug=societe_slug, actif=True)
    try:
        loader.get_template("vistia/modules.html")
        return render(request, "vistia/modules.html", _ctx(request, societe))
    except TemplateDoesNotExist:
        return HttpResponse(f"Modules V1..Vn – {societe.slug} (WIP)")

# ========= Saisie personnes =========
def saisie_personnes_home(request, societe_slug):
    societe = get_object_or_404(Societe, slug=societe_slug, actif=True)
    try:
        loader.get_template("vistia/clients.html")
        return render(request, "vistia/clients.html", _ctx(request, societe))
    except TemplateDoesNotExist:
        return HttpResponse(f"Saisie personnes – {societe.slug} (WIP)")

# ========= Annonces / Pub =========
def annonces_home(request, societe_slug):
    societe = get_object_or_404(Societe, slug=societe_slug, actif=True)
    try:
        loader.get_template("vistia/pub.html")
        return render(request, "vistia/pub.html", _ctx(request, societe))
    except TemplateDoesNotExist:
        return HttpResponse(f"Annonces – {societe.slug} (WIP)")

# ========= Lunettes (placeholder inchangé) =========
def lunettes_home(request, societe_slug):
    societe = get_object_or_404(Societe, slug=societe_slug, actif=True)
    return HttpResponse(f"Lunettes – {societe.slug} (WIP)")

# ========= Spécial (placeholder inchangé) =========
def special_home(request, societe_slug):
    societe = get_object_or_404(Societe, slug=societe_slug, actif=True)
    return HttpResponse(f"Spécial – {societe.slug} (WIP)")

# ========= Compta =========
def compta_home(request, societe_slug):
    societe = get_object_or_404(Societe, slug=societe_slug, actif=True)
    try:
        loader.get_template("societes/compta_home.html")
        return render(request, "societes/compta_home.html", _ctx(request, societe))
    except TemplateDoesNotExist:
        return HttpResponse(f"Compta – {societe.slug} (WIP)")

# ========= Dépensier =========
def depensier_home(request, societe_slug):
    societe = get_object_or_404(Societe, slug=societe_slug, actif=True)
    try:
        loader.get_template("depensier/home.html")
        return render(request, "depensier/home.html", _ctx(request, societe))
    except TemplateDoesNotExist:
        return HttpResponse(f"Dépensier – {societe.slug} (WIP)")
