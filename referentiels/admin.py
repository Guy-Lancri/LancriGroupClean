from django.contrib import admin

from .models import Langue, Pays, PaysLangue, TypeIdentification

@admin.register(Langue)
class LangueAdmin(admin.ModelAdmin):
    list_display = ("code", "nom", "nom_local", "actif")
    search_fields = ("code", "nom", "nom_local")


@admin.register(Pays)
class PaysAdmin(admin.ModelAdmin):
    list_display = (
    "code_iso2",
    "code_iso3",
    "nom",
    "nom_local",
    "actif",
)

    search_fields = (
        "code_iso2",
        "code_iso3",
        "nom",
        "nom_local",
    )

    list_filter = ("actif",)


    def get_actions(self, request):
        actions = super().get_actions(request)
        if "delete_selected" in actions:
            del actions["delete_selected"]
        return actions


@admin.register(PaysLangue)
class PaysLangueAdmin(admin.ModelAdmin):
    list_display = ("pays", "langue", "officielle", "ordre")
    list_filter = ("pays", "officielle")
    
@admin.register(TypeIdentification)
class TypeIdentificationAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "libelle",
        "priorite",
        "actif",
    )

    search_fields = (
        "code",
        "libelle",
    )

    list_filter = (
        "actif",
    )

    list_editable = (
        "priorite",
        "actif",
    )

    filter_horizontal = (
        "pays",
    )

    def get_actions(self, request):
        actions = super().get_actions(request)
        if "delete_selected" in actions:
            del actions["delete_selected"]
        return actions

