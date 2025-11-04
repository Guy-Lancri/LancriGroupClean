# ====================================================
#   Projet      : LancriGroup
#   Module      : OCR / Passerelle WhatsApp
#   Fichier     : admin.py
#   Auteur      : Nathalie (pour Guy / Bernard)
#   Ticket      : 3.4.5 — tests
#   Version     : v1.0
#   Créé le     : 03-11-2025 07h10 (Europe/Madrid) 🕓
#   Dernière modif : 03-11-2025 07h10 (Europe/Madrid) 🕓
#   Description : Admin lecture du journal WhatsApp (filtres + recherche)
#   Chemin      : C:\Users\Guy\LancriGroup\ocr\admin.py
# ====================================================

from django.contrib import admin
from .models import WhatsAppExchange


@admin.register(WhatsAppExchange)
class WhatsAppExchangeAdmin(admin.ModelAdmin):
    list_display = (
        "created_at", "phone", "direction", "kind",
        "status", "language", "expense_id", "file_hash_short",
    )
    list_filter = ("direction", "kind", "status", "language", "created_at")
    search_fields = ("phone", "expense_id", "file_hash", "message_text")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    readonly_fields = (
        "created_at", "phone", "language", "direction", "kind", "status",
        "file_hash", "expense_id", "message_text", "link", "meta",
    )
    fieldsets = (
        ("Informations principales", {
            "fields": ("created_at", "phone", "language", "direction", "kind", "status")
        }),
        ("Fichiers / Dépense", {
            "fields": ("file_hash", "expense_id", "link")
        }),
        ("Contenu", {
            "fields": ("message_text",)
        }),
        ("Métadonnées", {
            "fields": ("meta",)
        }),
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def file_hash_short(self, obj):
        return (obj.file_hash or "")[:12]
    file_hash_short.short_description = "hash"
