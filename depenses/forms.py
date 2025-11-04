

# ========= ** FORME - DEPENSES ** =========
#              Dernière modif : 27/09/2025 
#              06:30
# =========================================

from django import forms
from .models import Depense, DepenseCategory

class DepenseForm(forms.ModelForm):
    class Meta:
        model = Depense
        fields = ["date", "montant", "category", "commentaire", "justificatif"]

    def __init__(self, *args, **kwargs):
        societe = kwargs.pop("societe", None)
        super().__init__(*args, **kwargs)
        qs = DepenseCategory.objects.all()   # ✅ parenthèse corrigée
        if societe is not None:
            qs = qs.filter(societe=societe)
        qs = qs.order_by("name")
        self.fields["category"].queryset = qs
        self.fields["category"].choices = [
            (c.id, f"{'— ' * getattr(c, 'depth', 0)}{c.name}") for c in qs
        ]
