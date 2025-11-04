from django.db import models

class Societe(models.Model):
    slug = models.SlugField(max_length=64, unique=True)  # ex: "vistia"
    nom = models.CharField(max_length=128)
    theme_json = models.JSONField(default=dict, blank=True)  # ex: couleurs, chemins
    logo_path = models.CharField(max_length=255, blank=True, default="")  # ex: "vistia/icons/vistia.png"
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Société"
        verbose_name_plural = "Sociétés"

    def __str__(self):
        return self.nom
