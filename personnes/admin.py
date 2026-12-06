from django import forms
from django.contrib import admin

from .forms import PersonneForm
from .linguamigo import (
    branche_linguamigo_cochee,
    enregistrer_langues_a_apprendre,
)
from .models import (
    Personne,
    PersonneSociete,
    AccesUtilisateur,
    PersonneRole,
    ProfilLinguAmigo,
    ObjectifLangueLinguAmigo,
    SeanceCoursLinguAmigo,
)
from .services import synchroniser_branches


class PersonneAdminForm(PersonneForm):
    """Même picker Branches compact + langues LA que la fiche."""

    class Meta(PersonneForm.Meta):
        fields = [
            "type_personne",
            "nom",
            "prenom",
            "forme_juridique",
            "pays_residence",
            "pays_adresse",
            "ville",
            "email",
            "telephone",
            "langue_communication",
            "statut",
            "notes",
        ]


class PersonneRoleInline(admin.TabularInline):
    model = PersonneRole
    extra = 1


@admin.register(Personne)
class PersonneAdmin(admin.ModelAdmin):
    form = PersonneAdminForm
    list_display = ("nom", "prenom", "type_personne", "forme_juridique", "statut", "email")
    search_fields = ("nom", "prenom", "email")
    list_filter = ("type_personne", "statut")
    # Branches via picker compact du formulaire — plus d’inline table lourde.
    inlines = [PersonneRoleInline]
    change_form_template = "admin/personnes/personne/change_form.html"

    fieldsets = (
        (
            None,
            {
                "fields": (
                    "type_personne",
                    "nom",
                    "prenom",
                    "forme_juridique",
                    "statut",
                    "langue_communication",
                )
            },
        ),
        (
            "Branches LancriGroup",
            {
                "fields": ("branches", "langues_a_apprendre"),
                "description": (
                    "Menu compact + pastilles ✓. "
                    "LinguAmigo : clic pastille → langues à apprendre."
                ),
            },
        ),
        (
            "Coordonnées",
            {
                "fields": (
                    "pays_residence",
                    "pays_adresse",
                    "ville",
                    "email",
                    "telephone",
                    "notes",
                )
            },
        ),
    )

    class Media:
        css = {"all": ("personnes/branches_picker.css",)}
        js = ("personnes/branches_picker.js",)

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        # PersonneForm.save déjà synchronise si commit=True via ModelAdmin.
        # Garantir sync si le flux admin ne passe pas par form.save branches.
        if hasattr(form, "cleaned_data"):
            branches = form.cleaned_data.get("branches") or []
            synchroniser_branches(form.instance, branches)
            if branche_linguamigo_cochee(branches):
                enregistrer_langues_a_apprendre(
                    form.instance,
                    form.cleaned_data.get("langues_a_apprendre"),
                    auteur=getattr(request, "user", None),
                )


@admin.register(PersonneSociete)
class PersonneSocieteAdmin(admin.ModelAdmin):
    list_display = ("personne", "societe", "fonction", "statut_relation")
    list_filter = ("statut_relation", "societe")
    search_fields = ("personne__nom", "personne__prenom", "societe__nom")


@admin.register(AccesUtilisateur)
class AccesUtilisateurAdmin(admin.ModelAdmin):
    list_display = ("personne_societe", "user", "role", "statut_compte")
    list_filter = ("statut_compte",)


@admin.register(PersonneRole)
class PersonneRoleAdmin(admin.ModelAdmin):
    list_display = ("personne", "role", "evaluation_role", "date_evaluation")
    list_filter = ("role", "evaluation_role")
    search_fields = ("personne__nom", "personne__prenom")


@admin.register(ProfilLinguAmigo)
class ProfilLinguAmigoAdmin(admin.ModelAdmin):
    list_display = ("personne", "langue_a_apprendre", "updated_at")
    search_fields = ("personne__nom", "personne__prenom")
    list_filter = ("langue_a_apprendre",)
    filter_horizontal = ("langues_a_apprendre",)


@admin.register(ObjectifLangueLinguAmigo)
class ObjectifLangueLinguAmigoAdmin(admin.ModelAdmin):
    list_display = ("profil", "langue", "source", "capture_le", "updated_at")
    list_filter = ("langue", "source")
    search_fields = ("profil__personne__nom", "profil__personne__prenom", "but")


@admin.register(SeanceCoursLinguAmigo)
class SeanceCoursLinguAmigoAdmin(admin.ModelAdmin):
    list_display = (
        "date_seance",
        "langue",
        "numero",
        "niveau",
        "duree_quarts_heure",
        "valide",
        "obs_source",
        "profil",
    )
    list_filter = ("date_seance", "langue", "obs_source")
    search_fields = (
        "libelle",
        "profil__personne__nom",
        "profil__personne__prenom",
        "obs_rappel",
    )
