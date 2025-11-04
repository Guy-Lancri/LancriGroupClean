# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : forms.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.3 - Saisie & Ajustements
#   Version     : v2.0
#   Créé le     : 15-10-2025
#   Dernière modif : 15-10-2025 21H40 (Europe/Madrid) 🕓
#   Description : Formulaires de saisie et d’ajustement des dépenses
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\forms.py
# ====================================================

from django import forms
from .models import Depense

class DepenseForm(forms.ModelForm):
    class Meta:
        model = Depense
        fields = [
            "date", "categorie", "libelle", "montant_ht", "tva_pourcent",
            "mode_paiement", "piece_jointe"
        ]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "libelle": forms.TextInput(attrs={"class": "form-control"}),
            "montant_ht": forms.NumberInput(attrs={"step": "0.01", "class": "form-control"}),
            "tva_pourcent": forms.NumberInput(attrs={"step": "0.01", "class": "form-control"}),
            "mode_paiement": forms.TextInput(attrs={"class": "form-control"}),
        }

class AjustementForm(forms.ModelForm):
    class Meta:
        model = Depense
        fields = ["libelle", "montant_ht", "tva_pourcent", "piece_jointe"]

    def __init__(self, *args, **kwargs):
        original_depense = kwargs.pop("original_depense", None)
        super().__init__(*args, **kwargs)
        if original_depense:
            self.fields["libelle"].initial = f"Ajustement : {original_depense.libelle}"
