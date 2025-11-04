
# ========= ** MODELS COMPTA ** =========
#              Date : 24-09-2025
#                  10h30
# ======================================


from django.db import models
from django.utils import timezone


class Facture(models.Model):
    TYPE_CHOICES = [
        ('ACHAT', 'Achat'),
        ('VENTE', 'Vente'),
    ]

    numero = models.CharField(max_length=50, unique=True)  # ex: FA-2025-001
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    date_emission = models.DateField(default=timezone.now)
    client_fournisseur = models.CharField(max_length=200)
    montant_ht = models.DecimalField(max_digits=10, decimal_places=2)
    montant_ttc = models.DecimalField(max_digits=10, decimal_places=2)
    statut = models.CharField(
        max_length=20,
        choices=[
            ('EN_ATTENTE', 'En attente'),
            ('PAYEE', 'Payée'),
            ('ANNULEE', 'Annulée'),
        ],
        default='EN_ATTENTE',
    )

    def __str__(self):
        return f"{self.numero} ({self.type})"


class Paiement(models.Model):
    MODE_CHOICES = [
        ('VIREMENT', 'Virement bancaire'),
        ('CB', 'Carte bancaire'),
        ('ESPECES', 'Espèces'),
        ('CHEQUE', 'Chèque'),
    ]

    facture = models.ForeignKey(Facture, on_delete=models.CASCADE, related_name="paiements")
    date_paiement = models.DateField(default=timezone.now)
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    mode = models.CharField(max_length=20, choices=MODE_CHOICES)

    def __str__(self):
        return f"Paiement {self.montant}€ - {self.mode}"
