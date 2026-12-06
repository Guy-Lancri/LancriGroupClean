from django.db import models

class Societe(models.Model):
    """
    Branche LancriGroup (vocabulaire officiel NOTE 003).
    Nom de modèle historique : Societe — UI / CDC : « Branches ».
    """

    slug = models.SlugField(max_length=64, unique=True)
    nom = models.CharField(max_length=128)
    theme_json = models.JSONField(default=dict, blank=True)
    modules = models.JSONField(default=dict, blank=True)
    logo_path = models.CharField(max_length=255, blank=True, default="")
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Branche LancriGroup"
        verbose_name_plural = "Branches LancriGroup"

    def __str__(self):
        return self.nom
