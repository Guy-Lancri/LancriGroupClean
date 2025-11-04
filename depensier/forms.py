# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : forms.py
#   Auteur      : Guy (maj par Nathalie)
#   Ticket      : 3.4.3_V3 / Inline Dépense + Magasin + Justificatif
#   Version     : v2.1  (B5 — apprentissage auto + Portes sous-slug/devis/PR)
#   Créé le     : 26-09-2025 16:00
#   Dernière modif : 31-10-2025 11h15 (Europe/Madrid) 🕓
#   Description : Formulaires V3 (dépense, ligne, magasin, justificatif)
#                 + catégories hiérarchiques + formulaire INLINE Dépense
#                 + B5 : enregistrement apprentissage (magasin → catégorie)
#                 + Portes : expose sous_slug/devis_code + champs PR (heures/taux)
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\forms.py
# ====================================================
from django import forms
from django.forms import ModelForm
from django.core.exceptions import ValidationError

from .models import Categorie, Magasin, Depense, DepenseLigne, Justificatif
from .learning import enregistrer_feedback  # B5 — mémoire auto


# -----------------------------
# Helpers
# -----------------------------
class CategoryChoiceField(forms.ModelChoiceField):
    """Affiche 'Chemin > Complet' pour les catégories (avec sous-catégories)."""
    def label_from_instance(self, obj: Categorie) -> str:
        return obj.get_path_display()


def _add_css(form_or_field, css):
    """Ajoute des classes Tailwind/Custom (léger)."""
    if hasattr(form_or_field, "fields"):
        for f in form_or_field.fields.values():
            f.widget.attrs["class"] = (f.widget.attrs.get("class", "") + " " + css).strip()
    else:
        form_or_field.widget.attrs["class"] = (form_or_field.widget.attrs.get("class", "") + " " + css).strip()


# -----------------------------
# Magasin (création rapide inline)
# -----------------------------
class MagasinQuickForm(ModelForm):
    class Meta:
        model = Magasin
        fields = ["nom", "nif", "adresse", "ville", "pays", "telephone", "email"]
        widgets = {
            "nom": forms.TextInput(attrs={"placeholder": "Nom du magasin / fournisseur *"}),
            "nif": forms.TextInput(attrs={"placeholder": "NIF / TVA"}),
            "adresse": forms.TextInput(attrs={"placeholder": "Adresse"}),
            "ville": forms.TextInput(attrs={"placeholder": "Ville"}),
            "pays": forms.TextInput(attrs={"placeholder": "Pays"}),
            "telephone": forms.TextInput(attrs={"placeholder": "Téléphone"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_css(self, "input-base")

    def clean_nom(self):
        nom = (self.cleaned_data.get("nom") or "").strip()
        if not nom:
            raise ValidationError("Le nom est obligatoire.")
        return nom


# -----------------------------
# Dépense (formulaire principal)
# -----------------------------
class DepenseForm(ModelForm):
    # Catégorie hiérarchique lisible
    categorie = CategoryChoiceField(
        queryset=Categorie.objects.all().order_by("parent__nom", "nom"),
        required=False,
        empty_label="— (sans catégorie)"
    )
    date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))

    class Meta:
        model = Depense
        fields = [
            # Contexte / portes
            "sous_slug", "devis_code",
            # Données principales
            "date", "montant_total", "categorie", "magasin", "commentaire", "mode_paiement",
            # Prix de revient (portes posées)
            "heures_prevues", "taux_horaire_cible", "heures_reelles",
        ]
        widgets = {
            "sous_slug": forms.TextInput(attrs={"placeholder": "Chantier (sous-slug)"}),
            "devis_code": forms.TextInput(attrs={"placeholder": "Réf. devis"}),
            "montant_total": forms.NumberInput(attrs={"step": "0.01", "min": "0", "inputmode": "decimal"}),
            "commentaire": forms.TextInput(attrs={"placeholder": "Commentaire (optionnel)"}),
            "heures_prevues": forms.NumberInput(attrs={"step": "0.25", "min": "0", "inputmode": "decimal"}),
            "taux_horaire_cible": forms.NumberInput(attrs={"step": "0.01", "min": "0", "inputmode": "decimal"}),
            "heures_reelles": forms.NumberInput(attrs={"step": "0.25", "min": "0", "inputmode": "decimal"}),
        }

    def __init__(self, *args, **kwargs):
        # Retirer les kwargs non supportés par ModelForm
        kwargs.pop("societe", None)
        self._societe_slug = kwargs.pop("societe_slug", None)
        super().__init__(*args, **kwargs)

        _add_css(self, "input-base")

        # Magasins triés, filtrés par société si fourni
        qs_mag = Magasin.objects.all()
        if self._societe_slug:
            qs_mag = qs_mag.filter(societe_slug=self._societe_slug)
        self.fields["magasin"].queryset = qs_mag.order_by("nom")

    def clean_montant_total(self):
        mt = self.cleaned_data.get("montant_total")
        if mt is None or mt < 0:
            raise ValidationError("Le montant doit être positif.")
        return mt

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self._societe_slug:
            instance.societe_slug = self._societe_slug

        if commit:
            instance.save()

            # B5 — Enregistrer l’apprentissage si on a magasin + catégorie
            try:
                if instance.magasin and instance.categorie:
                    enregistrer_feedback(instance.magasin.nom, instance.categorie.nom)
            except Exception:
                # silencieux : l'échec mémoire ne bloque pas l'enregistrement
                pass

        return instance


# -----------------------------
# ✅ Dépense (formulaire INLINE, étape 1 V3)
# -----------------------------
class DepenseInlineForm(ModelForm):
    """
    Formulaire minimal pour la création INLINE d'une dépense (HTMX).
    Aligne strictement les champs existants du modèle Depense.
    Expose sous_slug/devis_code pour routage chantier et lien devis (portes).
    """
    categorie = CategoryChoiceField(
        queryset=Categorie.objects.all().order_by("parent__nom", "nom"),
        required=False,
        empty_label="— (sans catégorie)"
    )
    date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))

    class Meta:
        model = Depense
        fields = [
            # Portes (optionnels en inline)
            "sous_slug", "devis_code",
            # Données principales
            "date", "montant_total", "categorie", "magasin", "commentaire",
        ]
        widgets = {
            "sous_slug": forms.TextInput(attrs={"placeholder": "Chantier (sous-slug)"}),
            "devis_code": forms.TextInput(attrs={"placeholder": "Réf. devis"}),
            "montant_total": forms.NumberInput(attrs={"step": "0.01", "min": "0", "inputmode": "decimal"}),
            "commentaire": forms.TextInput(attrs={"placeholder": "Commentaire (optionnel)"}),
        }

    def __init__(self, *args, **kwargs):
        # Retirer les kwargs non supportés par ModelForm
        kwargs.pop("societe", None)
        self._societe_slug = kwargs.pop("societe_slug", None)
        super().__init__(*args, **kwargs)
        _add_css(self, "input-base")

        # Magasins triés, filtrés par société si fourni
        qs_mag = Magasin.objects.all()
        if self._societe_slug:
            qs_mag = qs_mag.filter(societe_slug=self._societe_slug)
        self.fields["magasin"].queryset = qs_mag.order_by("nom")

    def clean_montant_total(self):
        mt = self.cleaned_data.get("montant_total")
        if mt is None or mt <= 0:
            raise ValidationError("Le montant doit être strictement positif.")
        return mt

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self._societe_slug:
            instance.societe_slug = self._societe_slug

        if commit:
            instance.save()

            # B5 — Enregistrer l’apprentissage si on a magasin + catégorie
            try:
                if instance.magasin and instance.categorie:
                    enregistrer_feedback(instance.magasin.nom, instance.categorie.nom)
            except Exception:
                # silencieux : l'échec mémoire ne bloque pas l'enregistrement
                pass

        return instance


# -----------------------------
# Ligne de dépense (détail)
# -----------------------------
class DepenseLigneForm(ModelForm):
    categorie = CategoryChoiceField(
        queryset=Categorie.objects.all().order_by("parent__nom", "nom"),
        required=False,
        empty_label="— (choisir une sous-catégorie)"
    )

    class Meta:
        model = DepenseLigne
        fields = ["libelle", "categorie", "quantite", "unite", "prix_unitaire", "total"]
        widgets = {
            "libelle": forms.TextInput(attrs={"placeholder": "Libellé (ex: Saucisse)"}),
            "quantite": forms.NumberInput(attrs={"step": "0.001", "min": "0", "inputmode": "decimal"}),
            "unite": forms.TextInput(attrs={"placeholder": "ex: kg, L, u"}),
            "prix_unitaire": forms.NumberInput(attrs={"step": "0.0001", "min": "0", "inputmode": "decimal"}),
            "total": forms.NumberInput(attrs={"step": "0.01", "min": "0", "inputmode": "decimal"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_css(self, "input-base")


# -----------------------------
# Justificatif (upload simple)
# -----------------------------
class JustificatifForm(ModelForm):
    class Meta:
        model = Justificatif
        fields = ["fichier", "langue", "est_original", "note"]
        widgets = {
            "note": forms.TextInput(attrs={"placeholder": "Note (optionnel)"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_css(self, "input-base")
        # Renommer le libellé du champ 'fichier' en "Documentation"
        self.fields["fichier"].label = "Documentation"
