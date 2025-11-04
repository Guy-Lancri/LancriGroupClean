# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : models.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.3 — Saisie & Ajustements
#   Version     : v2.1
#   Créé le     : 15-10-2025
#   Dernière modif : 15-10-2025 20h25 (Europe/Madrid) 🕓
#   Description : Dépenses + Catégories + Ajustements (immutabilité) — version corrigée
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\models.py
# ====================================================

from decimal import Decimal, ROUND_HALF_UP
from django.db import models
from django.core.validators import MinValueValidator


class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nom


class Depense(models.Model):
    date = models.DateField()
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT)
    libelle = models.CharField(max_length=255)

    # Montants
    montant_ht = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))]
    )
    tva_pourcent = models.DecimalField(
        "TVA (%)",
        max_digits=5,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    montant_tva = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    montant_ttc = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))

    mode_paiement = models.CharField(max_length=50, blank=True, null=True)
    piece_jointe = models.FileField(upload_to="justificatifs/", blank=True, null=True)

    # Immutabilité & ajustements
    is_ajustement = models.BooleanField(default=False)
    ajuste = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="ajustements",
        help_text="Référence de la dépense d’origine si ajustement.",
    )

    class Meta:
        ordering = ("-date", "id")

    def __str__(self):
        return f"{self.date} - {self.libelle} ({self.montant_ttc} €)"

    def _q2(self, value: Decimal) -> Decimal:
        return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def save(self, *args, **kwargs):
        # Calculs automatiques TTC = HT + TVA ; TVA = HT * (tva_pourcent / 100)
        ht = self.montant_ht or Decimal("0.00")
        taux = self.tva_pourcent or Decimal("0.00")
        tva = ht * (taux / Decimal("100"))
        ttc = ht + tva
        self.montant_tva = self._q2(tva)
        self.montant_ttc = self._q2(ttc)

        # Cohérence : un ajustement doit cibler une dépense d’origine
        if self.is_ajustement and not self.ajuste:
            raise ValueError("Un ajustement doit référencer une dépense d’origine (champ 'ajuste').")

        super().save(*args, **kwargs)
