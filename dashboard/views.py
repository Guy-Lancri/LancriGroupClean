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

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect
from django.http import HttpResponse

from personnes.recherche import champs_consultables_pour, rechercher_personnes

# Miroir AL-24 — mêmes droits que LG-audit (groupe fiche / superuser).
GROUPE_ADMINISTRATEURS_LANCRI = "Administrateurs LancriGroup"


def _membre_administrateurs_lancri(user):
    return bool(user.is_superuser) or user.groups.filter(
        name=GROUPE_ADMINISTRATEURS_LANCRI
    ).exists()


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


@login_required
def linguamigo_placeholder(request):
    """
    Accueil provisoire LinguAmigo (LA) — AL-23 / AL-24 (miroir click-test).
    Recherche Personne sur place ; clic → fiche centrale (?from=la).
    AL-27 : « Démarrer la conversation » seulement si une Personne est connue.
    """
    from personnes.models import Personne

    q = (request.GET.get("q") or "").strip()
    resultats = []
    if q:
        if not _membre_administrateurs_lancri(request.user):
            raise PermissionDenied
        resultats = list(
            rechercher_personnes(
                q,
                champs_autorises=champs_consultables_pour(request.user),
            )[:50]
        )

    personne_sel = None
    raw_pk = (request.GET.get("personne") or "").strip()
    if raw_pk.isdigit():
        personne_sel = Personne.objects.filter(pk=int(raw_pk)).first()

    return render(
        request,
        "dashboard/linguamigo_placeholder.html",
        {
            "q": q,
            "resultats": resultats,
            "personne_sel": personne_sel,
            "modules_la_manquants": [
                "Dossier LA dédié",
                "Langues",
                "Compta",
                "Courriers",
            ],
        },
    )
