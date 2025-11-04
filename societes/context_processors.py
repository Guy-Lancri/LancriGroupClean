# ====================================================
#   Projet      : LancriGroup
#   Module      : Sociétés
#   Fichier     : context_processors.py
#   Auteur      : Guy
#   Ticket      : 3.4.6 / Fonds Compta & Dépensier
#   Version     : v1.7
#   Créé le     : 26-09-2025
#   Dernière modif : 12-10-2025 09H10 (Europe/Paris)
#   Description : THEME.background selon le module (Compta / Dépensier)
# ====================================================

from societes.models import Societe

def societe_theme(request):
    """
    Contexte global:
      - societe : objet Societe courant (via slug)
      - THEME.background : chemin du fond selon le module
    """
    rm = getattr(request, "resolver_match", None)
    if not rm:
        return {}

    slug = rm.kwargs.get("societe_slug")
    if not slug:
        return {}

    try:
        s = Societe.objects.get(slug=slug)
    except Societe.DoesNotExist:
        return {}

    # Détection du module (namespaces/app_names/view_name)
    namespaces = set(getattr(rm, "namespaces", []) or [])
    app_names  = set(getattr(rm, "app_names", []) or [])
    view_name  = getattr(rm, "view_name", "") or ""

    is_depensier = (
        "depensier" in namespaces
        or "depensier" in app_names
        or view_name.startswith("depensier:")
    )

    # Chemins fonds (norme tirets)
    fond_compta     = "dashboard/background/lancrigroup/fond/fond_vistia/fond-compta/fond-compta.png"
    fond_depensier  = "dashboard/background/lancrigroup/fond/fond_vistia/fond-compta/fond-depensier/fond-depensier.png"

    # Fond par défaut selon module
    default_bg = fond_depensier if is_depensier else fond_compta

    # On force un theme minimal avec 'background'
    theme = {}
    theme["background"] = default_bg

    return {
        "societe": s,
        "THEME": theme,
    }
