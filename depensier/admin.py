# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : admin.py
#   Auteur      : Guy (MAJ Nathalie)
#   Ticket      : 3.4.5 — Portes & Prix de revient (Admin)
#   Version     : v2.2
#   Dernière modif : 31-10-2025 🕓 10h50 (Europe/Madrid)
#   Description : Admin enrichi (sous-slug, devis, heures, taux horaire, marge)
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\admin.py
# ====================================================

from django.contrib import admin
from .models import Depense, Categorie, Magasin, Justif, BrouillonDepense, PorteEtat

# =============== CATEGORIE ===============
@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    def chemin(self, obj):
        return obj.get_path_display() if hasattr(obj, "get_path_display") else getattr(obj, "nom", str(obj))
    chemin.short_description = "Catégorie"
    list_display = ("chemin", "parent")
    search_fields = ("nom",)

# =============== MAGASIN ===============
@admin.register(Magasin)
class MagasinAdmin(admin.ModelAdmin):
    list_display = ("nom", "ville", "pays", "telephone", "email")
    search_fields = ("nom", "adresse", "ville", "pays", "telephone", "email")

# =============== DEPENSE ===============
@admin.register(Depense)
class DepenseAdmin(admin.ModelAdmin):
    def marge(self, obj):
        if obj.heures_prevues and obj.taux_horaire_cible and obj.heures_reelles:
            prevu = obj.heures_prevues * obj.taux_horaire_cible
            reel = obj.heures_reelles * obj.taux_horaire_cible
            ecart = reel - prevu
            pct = (ecart / prevu * 100) if prevu else 0
            return f"{pct:.1f}%"
        return "—"
    marge.short_description = "Écart (%)"

    list_display = (
        "date", "societe_slug", "sous_slug", "devis_code",
        "categorie", "magasin", "montant_total",
        "heures_prevues", "heures_reelles", "taux_horaire_cible", "marge"
    )
    list_filter = (
        "societe_slug", "sous_slug", "devis_code",
        "categorie", "magasin", "date", "mode_paiement"
    )
    search_fields = ("commentaire", "magasin__nom", "devis_code", "sous_slug")
    autocomplete_fields = ("categorie", "magasin")
    date_hierarchy = "date"
    readonly_fields = ("numero_achat",)

# =============== OCR — Justif ===============
@admin.register(Justif)
class JustifAdmin(admin.ModelAdmin):
    list_display = ("id", "societe_slug", "source", "statut", "received_at", "fichier")
    list_filter = ("source", "statut", "received_at")
    search_fields = ("societe_slug", "fichier")
    date_hierarchy = "received_at"
    readonly_fields = ("societe_slug", "fichier", "source", "statut", "received_at")

# =============== OCR — Brouillon ===============
@admin.register(BrouillonDepense)
class BrouillonDepenseAdmin(admin.ModelAdmin):
    list_display = ("id", "societe_slug", "fournisseur_nom", "montant_ttc", "date_facture", "confidence", "created_at")
    list_filter = ("created_at",)
    search_fields = ("societe_slug", "fournisseur_nom", "payee_free_text")
    date_hierarchy = "created_at"

# =============== PORTES ===============
@admin.register(PorteEtat)
class PorteEtatAdmin(admin.ModelAdmin):
    list_display = ("societe_slug", "nom_porte", "etat", "ouvert", "ferme", "changed_at", "document_id")
    list_filter = ("etat", "ouvert", "ferme", "changed_at")
    search_fields = ("societe_slug", "nom_porte", "document_id")
    date_hierarchy = "changed_at"
