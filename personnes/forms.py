from django import forms

from .models import Personne, ProfilLinguAmigo
from .services import branches_actives, synchroniser_branches
from .linguamigo import (
    LANGUES_LA_CODES,
    SLUG_BRANCHE_LINGUAMIGO,
    branche_linguamigo_cochee,
    enregistrer_langues_a_apprendre,
    langues_la_queryset,
)
from referentiels.models import Pays, Langue
from societes.models import Societe


class PersonneForm(forms.ModelForm):
    """
    Fiche Personne. Branches = PersonneSociete.
    LinguAmigo : langues à apprendre via pastille + menu (pas un select séparé).
    """

    date_naissance = forms.DateField(
        required=False,
        input_formats=[
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%d.%m.%Y",
            "%Y-%m-%d",  # HTML5 date / ISO
        ],
        widget=forms.DateInput(
            attrs={"placeholder": "jj-mm-aaaa", "autocomplete": "off"},
            format="%d-%m-%Y",
        ),
        error_messages={
            "invalid": "Entrez une date valide (jj-mm-aaaa ou jj/mm/aaaa).",
        },
    )

    langue_communication = forms.ModelChoiceField(
        queryset=Langue.objects.filter(actif=True).order_by("nom"),
        empty_label="--- Choisir une langue ---",
    )

    pays_residence = forms.ModelChoiceField(
        queryset=Pays.objects.filter(actif=True).order_by("nom"),
        empty_label="---------",
    )

    type_personne = forms.ChoiceField(
        choices=[
            ("PP", "Personne physique"),
            ("SOC", "Société"),
        ],
        initial="PP",
        widget=forms.RadioSelect(attrs={"class": "inline-radio"}),
    )

    branches = forms.ModelMultipleChoiceField(
        queryset=Societe.objects.filter(actif=True).order_by("nom"),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Branches LancriGroup",
        help_text="",
    )

    langues_a_apprendre = forms.ModelMultipleChoiceField(
        queryset=Langue.objects.filter(actif=True, code__in=LANGUES_LA_CODES),
        required=False,
        widget=forms.MultipleHiddenInput,
        label="Langues à apprendre",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for champ in (
            "identifiant_officiel",
            "nom",
            "prenom",
            "date_naissance",
            "rue",
            "numero",
            "boite",
            "code_postal",
            "ville",
            "province",
            "email",
            "telephone",
        ):
            if champ in self.fields:
                self.fields[champ].widget.attrs["autocomplete"] = "off"

        if self.instance and self.instance.pk:
            self.fields["branches"].initial = branches_actives(self.instance)

        exclure_pk = None
        if self.data.get("langue_communication"):
            try:
                exclure_pk = int(self.data.get("langue_communication"))
            except (TypeError, ValueError):
                exclure_pk = None
        elif self.instance and self.instance.langue_communication_id:
            exclure_pk = self.instance.langue_communication_id

        self.fields["langues_a_apprendre"].queryset = langues_la_queryset(exclure_pk)

        if self.instance and self.instance.pk and not self.data:
            profil = ProfilLinguAmigo.objects.filter(personne=self.instance).first()
            if profil is not None:
                ids = list(profil.langues_a_apprendre.values_list("pk", flat=True))
                if not ids and profil.langue_a_apprendre_id:
                    ids = [profil.langue_a_apprendre_id]
                if exclure_pk:
                    ids = [i for i in ids if i != exclure_pk]
                self.fields["langues_a_apprendre"].initial = ids

        self.linguamigo_branche_id = (
            Societe.objects.filter(slug=SLUG_BRANCHE_LINGUAMIGO, actif=True)
            .values_list("pk", flat=True)
            .first()
        )
        self.langues_la_options = list(
            Langue.objects.filter(actif=True, code__in=LANGUES_LA_CODES)
            .order_by("nom")
            .values("id", "code", "nom")
        )
        initial_ids = self.fields["langues_a_apprendre"].initial or []
        if self.data:
            if hasattr(self.data, "getlist"):
                initial_ids = self.data.getlist("langues_a_apprendre")
            else:
                raw = self.data.get("langues_a_apprendre", [])
                initial_ids = raw if isinstance(raw, (list, tuple)) else [raw]
        self.langues_a_apprendre_ids = [int(x) for x in initial_ids if str(x).isdigit()]

    def clean(self):
        cleaned = super().clean()
        branches = cleaned.get("branches") or []
        langue_com = cleaned.get("langue_communication")
        langues = list(cleaned.get("langues_a_apprendre") or [])

        # Capture 2 = LA cochée sans langue encore : autorisé (menu fermé, chip seul).
        if branche_linguamigo_cochee(branches):
            if langue_com and any(l.pk == langue_com.pk for l in langues):
                self.add_error(
                    "langues_a_apprendre",
                    "Une langue à apprendre ne peut pas être la langue de communication.",
                )
        return cleaned

    def save(self, commit=True, auteur=None):
        personne = super().save(commit=commit)
        if commit:
            synchroniser_branches(personne, self.cleaned_data.get("branches", []))
            if branche_linguamigo_cochee(self.cleaned_data.get("branches") or []):
                enregistrer_langues_a_apprendre(
                    personne,
                    self.cleaned_data.get("langues_a_apprendre"),
                    auteur=auteur,
                )
        else:
            self._branches_a_synchroniser = self.cleaned_data.get("branches", [])
            self._langues_a_apprendre = self.cleaned_data.get("langues_a_apprendre")
            self._auteur_langues = auteur
        return personne

    def sauvegarder_branches(self, personne, auteur=None):
        synchroniser_branches(
            personne,
            getattr(self, "_branches_a_synchroniser", self.cleaned_data.get("branches", [])),
        )
        if branche_linguamigo_cochee(
            getattr(self, "_branches_a_synchroniser", self.cleaned_data.get("branches", []))
        ):
            enregistrer_langues_a_apprendre(
                personne,
                getattr(
                    self,
                    "_langues_a_apprendre",
                    self.cleaned_data.get("langues_a_apprendre"),
                ),
                auteur=auteur or getattr(self, "_auteur_langues", None),
            )

    class Meta:
        model = Personne
        fields = [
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
            "statut",
            "langue_communication",
        ]
