from django.utils.functional import SimpleLazyObject
from societes.models import Societe

def _resolve_societe(request):
    try:
        slug = request.resolver_match.kwargs.get("societe_slug") if request.resolver_match else None
        if not slug:
            return None
        return Societe.objects.filter(slug=slug, actif=True).first()
    except Exception:
        return None

def societe_theme(request):
    societe = SimpleLazyObject(lambda: _resolve_societe(request))
    theme = societe.theme_json if societe and societe.theme_json else {}
    logo  = societe.logo_path if societe and societe.logo_path else ""
    return {"SOCIETE": societe, "THEME": theme, "LOGO": logo}
