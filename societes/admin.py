from django.contrib import admin
from .models import Societe

@admin.register(Societe)
class SocieteAdmin(admin.ModelAdmin):
    list_display = ("nom", "slug", "actif")
    search_fields = ("nom", "slug")
    list_filter = ("actif",)