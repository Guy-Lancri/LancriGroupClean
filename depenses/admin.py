
# ========= ** ADMIN DEPENSES** =========
#              Date : 25-09-2025
#                  04H15
# ======================================

from django.contrib import admin
from .models import Depense, DepenseCategory

@admin.register(DepenseCategory)
class DepenseCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "societe", "scope")
    list_filter = ("societe", "scope")
    search_fields = ("name",)

@admin.register(Depense)
class DepenseAdmin(admin.ModelAdmin):
    list_display = ("date", "category", "montant", "commentaire")
    list_filter = ("category__scope", "date")
    search_fields = ("commentaire",)
    autocomplete_fields = ("category",)
