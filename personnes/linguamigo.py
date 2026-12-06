# ====================================================
#   Module      : personnes
#   Fichier     : linguamigo.py
#   Tickets     : AL-25 langues / AL-26 journal + cahier cours
# ====================================================

from __future__ import annotations

from django.utils import timezone

from referentiels.models import Langue

LANGUES_LA_CODES = ("fr", "es", "nl", "en")
SLUG_BRANCHE_LINGUAMIGO = "linguamigo"

DUREE_QUARTS_CHOIX = (
    (1, "¼ h"),
    (2, "½ h"),
    (3, "¾ h"),
    (4, "1 h"),
    (6, "1½ h"),
    (8, "2 h"),
)


def langues_la_queryset(exclure_pk=None):
    qs = Langue.objects.filter(actif=True, code__in=LANGUES_LA_CODES).order_by("nom")
    if exclure_pk:
        qs = qs.exclude(pk=exclure_pk)
    return qs


def branche_linguamigo_cochee(branches) -> bool:
    return any(getattr(s, "slug", None) == SLUG_BRANCHE_LINGUAMIGO for s in (branches or []))


def _label_langues(langues):
    noms = [getattr(l, "nom", None) or str(l) for l in (langues or []) if l is not None]
    return ", ".join(noms) if noms else "(aucune)"


def journaliser_langues_a_apprendre(personne, langues, auteur=None):
    """Écrit une ligne PersonneJournal datée (date+heure + langues choisies)."""
    from .models import PersonneJournal

    maintenant = timezone.now()
    stamp = timezone.localtime(maintenant).strftime("%d/%m/%Y %H:%M")
    texte = f"[{stamp}] Langues à apprendre : {_label_langues(langues)}"
    return PersonneJournal.objects.create(
        personne=personne,
        texte=texte,
        cree_le=maintenant,
        auteur=auteur,
        ancienne_note=False,
    )


def enregistrer_langues_a_apprendre(personne, langues, auteur=None):
    """
    Upsert profil LA avec une ou plusieurs langues.
    Journalise chaque changement de jeu de langues (AL-26).
    Ne touche pas langue_communication.
    """
    from .models import ProfilLinguAmigo

    langues = [l for l in (langues or []) if l is not None]
    nouvelles_pks = {l.pk for l in langues}

    profil, created = ProfilLinguAmigo.objects.get_or_create(
        personne=personne,
        defaults={"langue_a_apprendre": langues[0] if langues else None},
    )
    if created:
        anciennes_pks = set()
    else:
        anciennes_pks = set(profil.langues_a_apprendre.values_list("pk", flat=True))

    profil.langues_a_apprendre.set(langues)
    premiere = langues[0] if langues else None
    if profil.langue_a_apprendre_id != (premiere.pk if premiere else None):
        profil.langue_a_apprendre = premiere
        profil.save(update_fields=["langue_a_apprendre", "updated_at"])
    else:
        profil.save(update_fields=["updated_at"])

    if anciennes_pks != nouvelles_pks:
        journaliser_langues_a_apprendre(personne, langues, auteur=auteur)
    return profil


def enregistrer_langue_a_apprendre(personne, langue):
    if langue is None:
        return None
    return enregistrer_langues_a_apprendre(personne, [langue])


def ajouter_seance_cours(
    profil,
    *,
    date_seance,
    duree_quarts_heure=1,
    numero=None,
    niveau="",
    libelle="",
    valide=True,
    langue=None,
):
    from .models import SeanceCoursLinguAmigo

    return SeanceCoursLinguAmigo.objects.create(
        profil=profil,
        date_seance=date_seance,
        duree_quarts_heure=max(1, int(duree_quarts_heure or 1)),
        numero=numero,
        niveau=(niveau or "").strip()[:40],
        libelle=(libelle or "").strip()[:120],
        valide=bool(valide),
        langue=langue,
    )


def enregistrer_objectifs_langue(
    profil,
    langue,
    *,
    but="",
    besoin_concret="",
    centres_interet="",
    source="saisie",
):
    """Upsert objectifs 0/1/3 pour une langue apprise (écriture directe LG)."""
    from .models import ObjectifLangueLinguAmigo

    if langue is None:
        raise ValueError("langue requise")
    source = source if source in (
        ObjectifLangueLinguAmigo.SOURCE_ORAL,
        ObjectifLangueLinguAmigo.SOURCE_SAISIE,
        ObjectifLangueLinguAmigo.SOURCE_MIXTE,
    ) else ObjectifLangueLinguAmigo.SOURCE_SAISIE
    obj, _created = ObjectifLangueLinguAmigo.objects.update_or_create(
        profil=profil,
        langue=langue,
        defaults={
            "but": (but or "").strip(),
            "besoin_concret": (besoin_concret or "").strip(),
            "centres_interet": (centres_interet or "").strip(),
            "capture_le": timezone.now(),
            "source": source,
        },
    )
    return obj


def source_depuis_champs(modes):
    """
    modes : itérable de 'oral' / 'saisie' (un par réponse remplie).
    → oral | saisie | mixte
    """
    from .models import ObjectifLangueLinguAmigo

    cleaned = [m for m in (modes or []) if m in ("oral", "saisie")]
    if not cleaned:
        return ObjectifLangueLinguAmigo.SOURCE_SAISIE
    kinds = set(cleaned)
    if kinds == {"oral"}:
        return ObjectifLangueLinguAmigo.SOURCE_ORAL
    if kinds == {"saisie"}:
        return ObjectifLangueLinguAmigo.SOURCE_SAISIE
    return ObjectifLangueLinguAmigo.SOURCE_MIXTE


def questions_entretien(langue_communication=None):
    """Libellés 0 / 1 / 3 — formulation Guy/Bernard (langue de communication, FR V0)."""
    return {
        "intro": (
            "Bonjour. Trois questions pour préparer vos cours : "
            "le but, le besoin, puis ce qui vous intéresse."
        ),
        "but": (
            "0 — Le but de l’apprentissage. "
            "Pourquoi voulez-vous apprendre cette langue ? (ex. pour les vacances)"
        ),
        "besoin": (
            "1 — Ce dont vous avez besoin. "
            "Dans quelle situation voulez-vous pouvoir vous débrouiller en premier ? "
            "(ex. faire vos courses, demander votre chemin)"
        ),
        "interets": (
            "3 — Ce qui vous intéresse. "
            "Qu’aimez-vous faire ou découvrir ? "
            "(ex. en vacances : moto, marché, plage…)"
        ),
        "outro": "Merci. J’enregistre vos réponses.",
    }


def questions_observations_seance():
    """Point 2 — Ce qui aide réellement à apprendre (notes séance, côté prof, FR V0)."""
    return {
        "intro": (
            "Point 2 — Ce qui aide réellement à apprendre. "
            "Notes de séance (professeur) : ce que l’élève comprend et sait dire, "
            "les aides utiles, ce qu’il retrouve plus tard."
        ),
        "comprehension": "Compréhension : qu’a-t-il / elle compris facilement ou difficilement ?",
        "production": "Production : ce qu’il / elle sait dire — aisance, hésitations ?",
        "prononciation": "Prononciation : points remarqués ?",
        "temps": "Temps / rythme : trop rapide, trop lent, silences ?",
        "aides": "Aides qui font avancer : traduction, répétition, ralentissement… ?",
        "rappel": "Quelques jours plus tard : que retrouve-t-il / elle seul(e) ? Rappel prochaine séance ?",
        "outro": "Observations enregistrées dans le Cahier.",
    }


def enregistrer_observations_seance(
    seance,
    *,
    comprehension="",
    production="",
    prononciation="",
    temps="",
    aides="",
    rappel="",
    source="saisie",
):
    """Écriture directe LG des observations point 2 sur la séance."""
    from .models import ObjectifLangueLinguAmigo

    source = source if source in (
        ObjectifLangueLinguAmigo.SOURCE_ORAL,
        ObjectifLangueLinguAmigo.SOURCE_SAISIE,
        ObjectifLangueLinguAmigo.SOURCE_MIXTE,
    ) else ObjectifLangueLinguAmigo.SOURCE_SAISIE
    seance.obs_comprehension = (comprehension or "").strip()
    seance.obs_production = (production or "").strip()
    seance.obs_prononciation = (prononciation or "").strip()
    seance.obs_temps = (temps or "").strip()
    seance.obs_aides = (aides or "").strip()
    seance.obs_rappel = (rappel or "").strip()
    seance.obs_source = source
    seance.obs_capture_le = timezone.now()
    seance.save(
        update_fields=[
            "obs_comprehension",
            "obs_production",
            "obs_prononciation",
            "obs_temps",
            "obs_aides",
            "obs_rappel",
            "obs_source",
            "obs_capture_le",
        ]
    )
    return seance


def langues_profil(profil):
    """Liste ordonnée des langues à apprendre du profil."""
    langues = list(profil.langues_a_apprendre.all().order_by("nom"))
    if not langues and profil.langue_a_apprendre_id:
        langues = [profil.langue_a_apprendre]
    return langues


def script_essai_oral_marche(objectif=None):
    """
    Premier essai de cours oral V0 — 1 tour « au marché » (exemple Bernard).
    Réutilise les objectifs 0/1/3 en contexte ; le script d’échange reste marché
    même si les intérêts saisis sont autres (ex. construction).
    """
    but = (getattr(objectif, "but", None) or "").strip() or "—"
    besoin = (getattr(objectif, "besoin_concret", None) or "").strip() or "—"
    interets = (getattr(objectif, "centres_interet", None) or "").strip() or "—"
    return {
        "theme": "au marché",
        "theme_note": (
            "Exemple d’échange demandé par Bernard. "
            "Les intérêts stockés pour cet élève peuvent être différents "
            "(ex. construction / finances) — on les affiche en contexte ; "
            "le tour d’essai reste « marché »."
        ),
        "but": but,
        "besoin": besoin,
        "interets": interets,
        "prof_phrase": "Buenos días. ¿Cuánto cuesta el kilo de tomates?",
        "prof_phrase_fr": "Bonjour. Combien coûte le kilo de tomates ?",
        "attendu": "Cuesta dos euros.",
        "attendu_alt": "Dos euros.",
        "correction_si_besoin": (
            "Proposition : « Cuesta dos euros. » "
            "Si l’élève a dit autre chose d’acceptable (prix + euros), valider et noter. "
            "Sinon, faire répéter lentement : Cuesta… dos… euros."
        ),
    }


def stats_cahier(seances):
    """Retourne (nb_seances, nb_jours) — jours = dates distinctes."""
    seances = list(seances)
    if not seances:
        return 0, 0
    jours = {s.date_seance for s in seances if s.date_seance}
    return len(seances), len(jours)
