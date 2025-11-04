# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : views.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.3 - Saisie & Ajustements
#   Version     : v2.1
#   Créé le     : 15-10-2025
#   Dernière modif : 16-10-2025 08H45 (Europe/Madrid) 🕓
#   Description : Liste + création + ajustement (compatible societe_slug)
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\views.py
# ====================================================

from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils.timezone import now

from .forms import DepenseForm, AjustementForm
from .models import Depense

def depense_list_view(request, societe_slug=None):
    """
    Liste placeholder (filtres GET + totaux à 0.00).
    Compatible /depensier/liste/ et /s/<societe_slug>/depensier/liste/
    """
    filters = {
        "date_from": request.GET.get("date_from") or "",
        "date_to": request.GET.get("date_to") or "",
        "categorie": request.GET.get("categorie") or "",
        "libelle": request.GET.get("libelle") or "",
        "montant_min": request.GET.get("montant_min") or "",
        "montant_max": request.GET.get("montant_max") or "",
        "mode_paiement": request.GET.get("mode_paiement") or "",
    }
    totals = {"total_ht": "0.00", "total_tva": "0.00", "total_ttc": "0.00"}
    context = {
        "filters": filters,
        "totals": totals,
        "societe_name": societe_slug or None,
        "client_name": None,
    }
    return render(request, "depensier/depensier_list.html", context)


def depense_create_view(request, societe_slug=None):
    """
    Création d’une dépense.
    """
    if request.method == "POST":
        form = DepenseForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect(_depensier_list_urlname(societe_slug))
    else:
        form = DepenseForm(initial={"date": now().date()})
    return render(request, "depensier/depense_form.html", {"form": form})


def depense_ajustement_create_view(request, pk: int, societe_slug=None):
    """
    Création d’un ajustement lié à une dépense d’origine.
    """
    original = get_object_or_404(Depense, pk=pk)
    if request.method == "POST":
        form = AjustementForm(request.POST, request.FILES)
        if form.is_valid():
            adj: Depense = form.save(commit=False)
            adj.date = original.date
            adj.categorie = original.categorie
            adj.mode_paiement = original.mode_paiement
            adj.is_ajustement = True
            adj.ajuste = original
            if not adj.libelle:
                adj.libelle = f"Ajustement : {original.libelle}"
            adj.save()
            return redirect(_depensier_list_urlname(societe_slug))
    else:
        form = AjustementForm(initial={"libelle": f"Ajustement : {original.libelle}"})
    return render(
        request,
        "depensier/depense_form.html",
        {"form": form, "original": original, "is_ajustement": True},
    )


# --------- Helpers ---------
def _depensier_list_urlname(societe_slug):
    """
    Redirige vers la liste selon que l’URL porte un societe_slug ou non.
    (Si tes urls 's/<slug:...>/depensier/' incluent depensier.urls via societes,
     tu peux garder 'depensier:list' dans les deux cas grâce au résolveur.)
    """
    return reverse("depensier:list")
