
# ========= ** MODELS DEPENSES** =========
#              Date : 25-09-2025
#                  04H00
# ======================================


from django.db import models
from django.utils import timezone
from societes.models import Societe

class DepenseCategory(models.Model):
    SCOPE_CHOICES = [('PRO', 'Professionnel'), ('PRIV', 'Privé')]
    societe = models.ForeignKey(Societe, on_delete=models.CASCADE, related_name="depense_categories")
    name = models.CharField(max_length=50)
    scope = models.CharField(max_length=4, choices=SCOPE_CHOICES, default='PRO')

    class Meta:
        unique_together = ('societe', 'name')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_scope_display()})"

class Depense(models.Model):
    date = models.DateField(default=timezone.now)
    category = models.ForeignKey(DepenseCategory, on_delete=models.PROTECT, related_name="depenses")
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    commentaire = models.CharField(max_length=255, blank=True, default="")
    justificatif = models.FileField(upload_to='justifs/', blank=True, null=True)  # optionnel

    def __str__(self):
        return f"{self.date} • {self.category.name} • {self.montant}€"
