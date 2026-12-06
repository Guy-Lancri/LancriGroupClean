# ====================================================
#   Module      : personnes
#   Fichier     : recherche.py
#   Ticket      : AL-24 / Recherche personne accueil LA (tous champs fiche)
#   Description : Recherche Dossier Central — champs consultables de la fiche.
#                 Ne modifie pas le parcours « Fiche de saisie ».
# ====================================================

from __future__ import annotations

import re
from datetime import datetime
from typing import Iterable

from django.db.models import Q, QuerySet

from .models import Personne

_SEP_ID = re.compile(r"[^A-Za-z0-9]+")

# Champs de la fiche réelle (form.html + PersonneForm) que l’utilisateur
# autorisé peut consulter. Une valeur hors de ce jeu / hors allowlist
# ne doit jamais faire apparaître une personne.
CHAMPS_FICHE_CONSULTABLES: frozenset[str] = frozenset(
    {
        "reference",
        "type_personne",
        "civilite",
        "nom",
        "prenom",
        "date_naissance",
        "rue",
        "numero",
        "boite",
        "code_postal",
        "ville",
        "province",
        "pays_residence",
        "identifiant_officiel",
        "email",
        "telephone",
        "email_reception_documents",
        "statut",
        "langue_communication",
        "branches",
        "journal",
    }
)

# Correspondances texte → codes (libellés affichés sur la fiche).
_TYPE_DOSSIER = {
    "pp": "PP",
    "personne physique": "PP",
    "soc": "SOC",
    "societe": "SOC",
    "société": "SOC",
}
_CIVILITE = {
    "m": "M",
    "monsieur": "M",
    "mme": "MME",
    "madame": "MME",
}
_STATUT = {
    "en cours": "EN_COURS",
    "actif": "ACTIF",
    "en attente": "EN_ATTENTE",
    "bloque": "BLOQUE",
    "bloqué": "BLOQUE",
    "archive": "ARCHIVE",
    "archivé": "ARCHIVE",
}


def normaliser_identifiant(valeur: str) -> str:
    """Ignore séparateurs (espaces, tirets, points) ; compare en majuscules."""
    return _SEP_ID.sub("", (valeur or "")).upper()


def champs_consultables_pour(user) -> frozenset[str]:
    """
    Droits existants : accès fiche complet (groupe Administrateurs LancriGroup
    ou superuser) → tous les champs consultables ; sinon aucun.
    Pas de droits champ-par-champ encore ; l’allowlist prépare la règle
    « champ non autorisé ne déclenche pas un résultat ».
    """
    if user is None or not getattr(user, "is_authenticated", False):
        return frozenset()
    if getattr(user, "is_superuser", False):
        return CHAMPS_FICHE_CONSULTABLES
    if user.groups.filter(name="Administrateurs LancriGroup").exists():
        return CHAMPS_FICHE_CONSULTABLES
    return frozenset()


def _parse_date(token: str):
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(token, fmt).date()
        except ValueError:
            continue
    return None


def _autorise(champs: frozenset[str], nom: str) -> bool:
    return nom in champs


def _a_relation(nom: str) -> bool:
    """True si le reverse/related name existe sur Personne (ex. journal)."""
    return any(r.get_accessor_name() == nom for r in Personne._meta.related_objects)


def _q_jeton(jeton: str, champs: frozenset[str]) -> Q:
    """Correspondance partielle sur les champs autorisés (AND entre jetons)."""
    filtre = Q()
    ajoute = False

    def add(cond: Q):
        nonlocal filtre, ajoute
        filtre |= cond
        ajoute = True

    if _autorise(champs, "nom"):
        add(Q(nom__icontains=jeton))
    if _autorise(champs, "prenom"):
        add(Q(prenom__icontains=jeton))
    if _autorise(champs, "rue"):
        add(Q(rue__icontains=jeton))
    if _autorise(champs, "numero"):
        add(Q(numero__icontains=jeton))
    if _autorise(champs, "boite"):
        add(Q(boite__icontains=jeton))
    if _autorise(champs, "code_postal"):
        add(Q(code_postal__icontains=jeton))
    if _autorise(champs, "ville"):
        add(Q(ville__icontains=jeton))
    if _autorise(champs, "province"):
        add(Q(province__icontains=jeton))
    if _autorise(champs, "telephone"):
        add(Q(telephone__icontains=jeton))
    if _autorise(champs, "email"):
        add(Q(email__icontains=jeton))
    if _autorise(champs, "email_reception_documents"):
        add(Q(email_reception_documents__icontains=jeton))
    if _autorise(champs, "pays_residence"):
        add(Q(pays_residence__nom__icontains=jeton))
        add(Q(pays_residence__nom_local__icontains=jeton))
        add(Q(pays_residence__code_iso2__iexact=jeton))
    if _autorise(champs, "langue_communication"):
        add(Q(langue_communication__nom__icontains=jeton))
        add(Q(langue_communication__code__iexact=jeton))
    if _autorise(champs, "branches"):
        add(Q(rattachements_branches__societe__nom__icontains=jeton))
        add(Q(rattachements_branches__societe__slug__icontains=jeton))
    if _autorise(champs, "journal") and _a_relation("journal"):
        add(Q(journal__texte__icontains=jeton))

    if _autorise(champs, "reference") and jeton.isdigit():
        try:
            add(Q(reference=int(jeton)))
        except (TypeError, ValueError):
            pass

    if _autorise(champs, "date_naissance"):
        date = _parse_date(jeton)
        if date is not None:
            add(Q(date_naissance=date))

    if _autorise(champs, "type_personne"):
        code = _TYPE_DOSSIER.get(jeton.casefold())
        if code:
            add(Q(type_personne=code))
        elif jeton.upper() in ("PP", "SOC"):
            add(Q(type_personne=jeton.upper()))

    if _autorise(champs, "civilite"):
        code = _CIVILITE.get(jeton.casefold())
        if code:
            add(Q(civilite=code))
        elif jeton.upper() in ("M", "MME"):
            add(Q(civilite=jeton.upper()))

    if _autorise(champs, "statut"):
        code = _STATUT.get(jeton.casefold())
        if code:
            add(Q(statut=code))
        elif jeton.upper() in {c for c, _ in Personne.STATUT_CHOICES}:
            add(Q(statut=jeton.upper()))

    if not ajoute:
        # Aucun champ autorisé ne peut matcher ce jeton → aucun résultat.
        return Q(pk__in=[])
    return filtre


def _pks_identifiant_officiel_complet(texte: str) -> list[int]:
    """
    Identifiant officiel (NIE/NIF/NISS…) : numéro complet uniquement,
    séparateurs ignorés. Pas de correspondance partielle.
    """
    cible = normaliser_identifiant(texte)
    if len(cible) < 5:
        return []
    pks = []
    for pk, brut in (
        Personne.objects.exclude(identifiant_officiel="")
        .exclude(identifiant_officiel__isnull=True)
        .values_list("pk", "identifiant_officiel")
        .iterator()
    ):
        if normaliser_identifiant(brut) == cible:
            pks.append(pk)
    return pks


def rechercher_personnes(
    texte: str,
    type_personne: str | None = "PP",
    champs_autorises: Iterable[str] | None = None,
) -> QuerySet:
    """
    Un seul champ : jetons AND (ex. « nom rue »), plus match ID officiel complet.
    `champs_autorises` : seuls ces champs consultables participent au match.
    """
    texte = (texte or "").strip()
    if not texte:
        return Personne.objects.none()

    if champs_autorises is None:
        champs = CHAMPS_FICHE_CONSULTABLES
    else:
        champs = frozenset(champs_autorises) & CHAMPS_FICHE_CONSULTABLES
    if not champs:
        return Personne.objects.none()

    base = Personne.objects.all()
    if type_personne:
        base = base.filter(type_personne=type_personne)

    jetons = [j for j in re.split(r"\s+", texte) if j]
    filtre = Q()
    for jeton in jetons:
        filtre &= _q_jeton(jeton, champs)

    if _autorise(champs, "identifiant_officiel"):
        pks_id = _pks_identifiant_officiel_complet(texte)
        if pks_id:
            filtre = filtre | Q(pk__in=pks_id)

    return base.filter(filtre).order_by("nom", "prenom", "reference").distinct()
