from datetime import datetime

from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone
from django.http import JsonResponse

from .models import (
    Personne,
    PersonneJournal,
    ProfilLinguAmigo,
    ObjectifLangueLinguAmigo,
    SeanceCoursLinguAmigo,
)
from .forms import PersonneForm
from .linguamigo import (
    DUREE_QUARTS_CHOIX,
    ajouter_seance_cours,
    enregistrer_objectifs_langue,
    enregistrer_observations_seance,
    langues_profil,
    questions_entretien,
    questions_observations_seance,
    script_essai_oral_marche,
    source_depuis_champs,
    stats_cahier,
)

from referentiels.models import Langue, Pays


def _depuis_la(request):
    """Parcours LA → fiche (query/POST from=la)."""
    return (request.GET.get("from") or request.POST.get("from") or "") == "la"


def _url_retour_apres_save(request):
    if _depuis_la(request):
        return reverse("dashboard:linguamigo_placeholder")
    return reverse("personnes_list")


def _url_retour_fiche_la(personne):
    return f"{reverse('personne_edit', args=[personne.pk])}?from=la"


def personnes_list(request):
    personnes = Personne.objects.all().order_by("nom")

    query = request.GET.get("q")
    if query:
        personnes = personnes.filter(
            Q(nom__icontains=query) |
            Q(prenom__icontains=query) |
            Q(email__icontains=query)
        )

    return render(request, "personnes/list.html", {"personnes": personnes})


def pays_identification(request, pk):
    pays = get_object_or_404(Pays, pk=pk)

    type_identification = (
        pays.types_identification
        .filter(actif=True)
        .order_by("priorite", "code")
        .first()
    )

    return JsonResponse({
        "code": pays.code_iso2,
        "type": type_identification.code if type_identification else "",
        "masque": type_identification.masque_saisie if type_identification else "",
        "placeholder": type_identification.placeholder if type_identification else "",
        "prefixe_tel": pays.prefixe_tel,
    })


def personne_create(request):
    depuis_la = _depuis_la(request)
    if request.method == "POST":
        form = PersonneForm(request.POST)

        if form.is_valid():
            auteur = request.user if getattr(request.user, "is_authenticated", False) else None
            personne = form.save(auteur=auteur)
            # Après création LA : ouvrir la fiche créée (preuve de persistance)
            if depuis_la:
                return redirect(f"{reverse('personne_edit', args=[personne.pk])}?from=la")
            return redirect(_url_retour_apres_save(request))
    else:
        form = PersonneForm()

    return render(request, "personnes/form.html", {
        "form": form,
        "depuis_la": depuis_la,
    })


def personne_edit(request, pk):
    personne = get_object_or_404(Personne, pk=pk)
    depuis_la = _depuis_la(request)
    auteur = request.user if getattr(request.user, "is_authenticated", False) else None

    if request.method == "POST":
        form = PersonneForm(request.POST, instance=personne)
        if form.is_valid():
            form.save(auteur=auteur)
            return redirect(_url_retour_apres_save(request))
    else:
        form = PersonneForm(instance=personne)

    return render(request, "personnes/form.html", {
        "form": form,
        "personne": personne,
        "depuis_la": depuis_la,
    })


def personne_journal_la(request, pk):
    """Page Journal LA — lignes de changement de langues (date/heure/choix)."""
    personne = get_object_or_404(Personne, pk=pk)
    entrees = (
        PersonneJournal.objects.filter(
            personne=personne,
            texte__icontains="Langues à apprendre",
        )
        .order_by("-cree_le", "-pk")
    )
    return render(request, "personnes/journal_la.html", {
        "personne": personne,
        "entrees": entrees,
        "depuis_la": True,
    })


def personne_cahier_la(request, pk):
    """Page Cahier de cours V0 — liste (dernière séance en haut) + ajout."""
    personne = get_object_or_404(Personne, pk=pk)
    profil, _ = ProfilLinguAmigo.objects.get_or_create(personne=personne)

    langues_apprendre = list(profil.langues_a_apprendre.all().order_by("nom"))
    if not langues_apprendre and profil.langue_a_apprendre_id:
        langues_apprendre = [profil.langue_a_apprendre]

    if request.method == "POST" and "cahier_ajouter" in request.POST:
        raw_date = (request.POST.get("cahier_date") or "").strip()
        try:
            date_seance = datetime.strptime(raw_date, "%Y-%m-%d").date()
        except ValueError:
            date_seance = timezone.localdate()
        raw_num = (request.POST.get("cahier_numero") or "").strip()
        try:
            numero = int(raw_num) if raw_num else None
        except ValueError:
            numero = None
        try:
            duree = int(request.POST.get("cahier_duree") or 1)
        except ValueError:
            duree = 1
        valide = request.POST.get("cahier_valide") in ("1", "on", "true", "True")
        langue = None
        raw_langue = (request.POST.get("cahier_langue") or "").strip()
        if raw_langue.isdigit():
            langue = next(
                (l for l in langues_apprendre if l.pk == int(raw_langue)),
                None,
            )
            if langue is None:
                langue = Langue.objects.filter(pk=int(raw_langue), actif=True).first()
        ajouter_seance_cours(
            profil,
            date_seance=date_seance,
            duree_quarts_heure=duree,
            numero=numero,
            niveau=request.POST.get("cahier_niveau") or "",
            libelle=request.POST.get("cahier_libelle") or "",
            valide=valide if "cahier_valide" in request.POST else True,
            langue=langue,
        )
        return redirect(reverse("personne_cahier_la", args=[personne.pk]))

    seances = list(profil.seances_cours.select_related("langue").all())
    nb_seances, nb_jours = stats_cahier(seances)
    return render(request, "personnes/cahier_la.html", {
        "personne": personne,
        "profil_la": profil,
        "cahier_seances": seances,
        "nb_seances": nb_seances,
        "nb_jours": nb_jours,
        "duree_choix": DUREE_QUARTS_CHOIX,
        "langues_apprendre": langues_apprendre,
        "depuis_la": True,
    })


def personne_entretien_la(request, pk):
    """Page Entretien staff — objectifs 0/1/3 par langue (côté prof)."""
    personne = get_object_or_404(Personne, pk=pk)
    profil, _ = ProfilLinguAmigo.objects.get_or_create(personne=personne)
    objectifs = list(
        ObjectifLangueLinguAmigo.objects.filter(profil=profil)
        .select_related("langue")
        .order_by("langue__nom")
    )
    return render(request, "personnes/entretien_la.html", {
        "personne": personne,
        "profil_la": profil,
        "objectifs": objectifs,
        "depuis_la": True,
    })


def personne_conversation_la(request, pk):
    """
    Démarrer la conversation — identité = fiche ouverte (pk).
    Oral (TTS/STT navigateur) + saisie fallback ; écriture directe LG.
    """
    personne = get_object_or_404(Personne, pk=pk)
    profil, _ = ProfilLinguAmigo.objects.get_or_create(personne=personne)
    langues_apprendre = list(profil.langues_a_apprendre.all().order_by("nom"))
    if not langues_apprendre and profil.langue_a_apprendre_id:
        langues_apprendre = [profil.langue_a_apprendre]

    questions = questions_entretien(personne.langue_communication)
    erreur = ""

    if request.method == "POST":
        raw_langue = (request.POST.get("langue_cible") or "").strip()
        langue = None
        if raw_langue.isdigit():
            langue = next(
                (l for l in langues_apprendre if l.pk == int(raw_langue)),
                None,
            )
        if langue is None and len(langues_apprendre) == 1:
            langue = langues_apprendre[0]
        if langue is None:
            erreur = "Choisissez la langue à apprendre pour cet entretien."
        else:
            # Modes par question (oral / saisie) → source globale cohérente
            modes = [
                (request.POST.get("mode_but") or "saisie").strip(),
                (request.POST.get("mode_besoin_concret") or "saisie").strip(),
                (request.POST.get("mode_centres_interet") or "saisie").strip(),
            ]
            source = (request.POST.get("source") or "").strip()
            if source not in ("oral", "saisie", "mixte"):
                source = source_depuis_champs(modes)
            enregistrer_objectifs_langue(
                profil,
                langue,
                but=request.POST.get("but") or "",
                besoin_concret=request.POST.get("besoin_concret") or "",
                centres_interet=request.POST.get("centres_interet") or "",
                source=source,
            )
            return redirect(reverse("personne_entretien_la", args=[personne.pk]))

    objectif_existant = None
    langue_preselect = langues_apprendre[0] if len(langues_apprendre) == 1 else None
    if langue_preselect:
        objectif_existant = ObjectifLangueLinguAmigo.objects.filter(
            profil=profil, langue=langue_preselect
        ).first()

    return render(request, "personnes/conversation_la.html", {
        "personne": personne,
        "profil_la": profil,
        "langues_apprendre": langues_apprendre,
        "langue_communication": personne.langue_communication,
        "questions": questions,
        "objectif_existant": objectif_existant,
        "langue_preselect": langue_preselect,
        "erreur": erreur,
        "depuis_la": True,
    })


def personne_seance_demarrer_la(request, pk):
    """Démarrer une séance de cours — personne connue, langue cible à apprendre."""
    personne = get_object_or_404(Personne, pk=pk)
    profil, _ = ProfilLinguAmigo.objects.get_or_create(personne=personne)
    langues_apprendre = langues_profil(profil)
    erreur = ""
    objectif = None

    if request.method == "POST":
        raw_langue = (request.POST.get("langue_cible") or "").strip()
        langue = None
        if raw_langue.isdigit():
            langue = next(
                (l for l in langues_apprendre if l.pk == int(raw_langue)),
                None,
            )
        if langue is None and len(langues_apprendre) == 1:
            langue = langues_apprendre[0]
        if langue is None:
            erreur = "Choisissez la langue à apprendre pour cette séance."
        else:
            raw_date = (request.POST.get("date_seance") or "").strip()
            try:
                date_seance = datetime.strptime(raw_date, "%Y-%m-%d").date()
            except ValueError:
                date_seance = timezone.localdate()
            try:
                duree = int(request.POST.get("duree") or 4)
            except ValueError:
                duree = 4
            raw_num = (request.POST.get("numero") or "").strip()
            try:
                numero = int(raw_num) if raw_num else None
            except ValueError:
                numero = None
            apres = (request.POST.get("apres") or "essai").strip()
            seance = ajouter_seance_cours(
                profil,
                date_seance=date_seance,
                duree_quarts_heure=duree,
                numero=numero,
                niveau=(request.POST.get("niveau") or "").strip(),
                libelle="essai-oral-marche" if apres == "essai" else "",
                langue=langue,
                valide=True,
            )
            if apres == "obs":
                return redirect(
                    reverse("personne_seance_obs_la", args=[personne.pk, seance.pk])
                )
            return redirect(
                reverse("personne_seance_essai_oral_la", args=[personne.pk, seance.pk])
            )

    langue_preselect = langues_apprendre[0] if len(langues_apprendre) == 1 else None
    if langue_preselect:
        objectif = ObjectifLangueLinguAmigo.objects.filter(
            profil=profil, langue=langue_preselect
        ).first()

    return render(request, "personnes/seance_demarrer_la.html", {
        "personne": personne,
        "profil_la": profil,
        "langues_apprendre": langues_apprendre,
        "langue_preselect": langue_preselect,
        "objectif": objectif,
        "duree_choix": DUREE_QUARTS_CHOIX,
        "date_defaut": timezone.localdate().isoformat(),
        "erreur": erreur,
        "depuis_la": True,
    })


def personne_seance_obs_la(request, pk, seance_id):
    """Observations point 2 (côté prof) — oral et/ou écrit, liées à la séance."""
    personne = get_object_or_404(Personne, pk=pk)
    profil, _ = ProfilLinguAmigo.objects.get_or_create(personne=personne)
    seance = get_object_or_404(
        SeanceCoursLinguAmigo, pk=seance_id, profil=profil
    )
    questions = questions_observations_seance()
    erreur = ""

    if request.method == "POST":
        modes = [
            (request.POST.get("mode_obs_comprehension") or "saisie").strip(),
            (request.POST.get("mode_obs_production") or "saisie").strip(),
            (request.POST.get("mode_obs_prononciation") or "saisie").strip(),
            (request.POST.get("mode_obs_temps") or "saisie").strip(),
            (request.POST.get("mode_obs_aides") or "saisie").strip(),
            (request.POST.get("mode_obs_rappel") or "saisie").strip(),
        ]
        source = (request.POST.get("source") or "").strip()
        if source not in ("oral", "saisie", "mixte"):
            source = source_depuis_champs(modes)
        enregistrer_observations_seance(
            seance,
            comprehension=request.POST.get("obs_comprehension") or "",
            production=request.POST.get("obs_production") or "",
            prononciation=request.POST.get("obs_prononciation") or "",
            temps=request.POST.get("obs_temps") or "",
            aides=request.POST.get("obs_aides") or "",
            rappel=request.POST.get("obs_rappel") or "",
            source=source,
        )
        return redirect(reverse("personne_cahier_la", args=[personne.pk]))

    return render(request, "personnes/seance_obs_la.html", {
        "personne": personne,
        "profil_la": profil,
        "seance": seance,
        "questions": questions,
        "erreur": erreur,
        "depuis_la": True,
    })


def personne_seance_essai_oral_la(request, pk, seance_id):
    """
    Stub minimal — 1er essai cours oral (1 tour).
    Prof phrase → réponse élève (oral/écrit) → correction immédiate si besoin.
    Réutilise objectifs + séance Cahier ; hors corps fiche identité.
    """
    personne = get_object_or_404(Personne, pk=pk)
    profil, _ = ProfilLinguAmigo.objects.get_or_create(personne=personne)
    seance = get_object_or_404(
        SeanceCoursLinguAmigo, pk=seance_id, profil=profil
    )
    objectif = None
    if seance.langue_id:
        objectif = ObjectifLangueLinguAmigo.objects.filter(
            profil=profil, langue=seance.langue
        ).first()
    script = script_essai_oral_marche(objectif)
    message = ""

    if request.method == "POST":
        reponse = (request.POST.get("reponse_eleve") or "").strip()
        mode = (request.POST.get("mode_reponse_eleve") or "saisie").strip()
        if mode not in ("oral", "saisie"):
            mode = "saisie"
        vouloir_correction = request.POST.get("demander_correction") in (
            "1", "on", "true", "True",
        )
        note_prof = (request.POST.get("note_correction") or "").strip()

        attendu_norm = script["attendu"].lower().replace(".", "").strip()
        reponse_norm = reponse.lower().replace(".", "").strip()
        ok_approx = bool(reponse) and (
            attendu_norm in reponse_norm
            or "euro" in reponse_norm
            or script["attendu_alt"].lower().replace(".", "") in reponse_norm
        )

        if vouloir_correction or (reponse and not ok_approx):
            correction = script["correction_si_besoin"]
            if note_prof:
                correction = f"{correction}\nNote prof : {note_prof}"
        elif reponse and ok_approx:
            correction = "Réponse acceptable — pas de correction forcée."
            if note_prof:
                correction = f"{correction}\nNote prof : {note_prof}"
        else:
            correction = note_prof or ""

        enregistrer_observations_seance(
            seance,
            comprehension=seance.obs_comprehension or "",
            production=reponse,
            prononciation=seance.obs_prononciation or "",
            temps=seance.obs_temps or "",
            aides=correction,
            rappel=(
                seance.obs_rappel
                or f"Essai oral « {script['theme']} » — 1 tour (phrase prof + réponse)."
            ),
            source="oral" if mode == "oral" else "saisie",
        )
        if not (seance.libelle or "").strip():
            seance.libelle = "essai-oral-marche"
            seance.save(update_fields=["libelle"])
        message = "Tour enregistré dans le Cahier (production + aides/correction)."
        seance.refresh_from_db()

    return render(request, "personnes/seance_essai_oral_la.html", {
        "personne": personne,
        "profil_la": profil,
        "seance": seance,
        "objectif": objectif,
        "script": script,
        "message": message,
        "depuis_la": True,
    })


def _chercher_fiches(texte, type_personne=None):
    texte = (texte or "").strip()
    if not texte:
        return Personne.objects.none()
    fiches = Personne.objects.all()
    if type_personne:
        fiches = fiches.filter(type_personne=type_personne)
    filtre = (
        Q(nom__icontains=texte)
        | Q(prenom__icontains=texte)
        | Q(telephone__icontains=texte)
        | Q(email__icontains=texte)
        | Q(identifiant_officiel__icontains=texte)
    )
    if texte.isdigit():
        filtre = filtre | Q(reference=int(texte))
    return fiches.filter(filtre).order_by("type_personne", "nom", "prenom")


def fiche_saisie(request):
    depuis_la = _depuis_la(request)
    etape = request.GET.get("etape", "")
    if etape != "pp":
        etape = ""
    q = (request.GET.get("q") or "").strip()
    qpp = (request.GET.get("qpp") or "").strip()
    return render(request, "personnes/fiche_saisie.html", {
        "etape": etape,
        "q": q,
        "qpp": qpp,
        "depuis_la": depuis_la,
        "resultats": _chercher_fiches(q),
        "resultats_pp": (
            _chercher_fiches(qpp, "PP")
            if qpp
            else Personne.objects.filter(type_personne="PP").order_by("nom", "prenom")
        ) if etape == "pp" else Personne.objects.none(),
    })


def personne_toggle_statut(request, pk):
    personne = get_object_or_404(Personne, pk=pk)

    if personne.statut == "ACTIF":
        personne.statut = "INACTIF"
    else:
        personne.statut = "ACTIF"

    personne.save()
    return redirect("personnes_list")
