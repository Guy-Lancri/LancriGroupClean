from django.db import models


class Langue(models.Model):
    code = models.CharField(max_length=5, unique=True)
    nom = models.CharField(max_length=100)
    nom_local = models.CharField(max_length=100)
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ["nom"]
        verbose_name = "Langue"
        verbose_name_plural = "Langues"

    def __str__(self):
        return self.nom
    
class Pays(models.Model):
        code_iso2 = models.CharField(max_length=2, unique=True)
        code_iso3 = models.CharField(max_length=3, unique=True)

        nom = models.CharField(max_length=100)
        nom_local = models.CharField(max_length=100)
        
        prefixe_tel = models.CharField(max_length=5, blank=True)

        actif = models.BooleanField(default=True)
        identifiant_officiel = models.CharField(max_length=20, blank=True)
        masque_identifiant = models.CharField(max_length=50, blank=True)
        regle_identifiant = models.CharField(max_length=100, blank=True)

        class Meta:
            ordering = ["nom"]
            verbose_name = "Pays"
            verbose_name_plural = "Pays"


        def __str__(self):
            return self.nom
            
class PaysLangue(models.Model):
    pays = models.ForeignKey(
        Pays,
        on_delete=models.CASCADE,
        related_name="langues_officielles"
    )

    langue = models.ForeignKey(
        Langue,
        on_delete=models.CASCADE
    )

    officielle = models.BooleanField(default=True)

    ordre = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["pays", "ordre"]
        unique_together = ("pays", "langue")

    def __str__(self):
        return f"{self.pays} - {self.langue}"
        
class TypeIdentification(models.Model):
    code = models.CharField(max_length=20, unique=True)
    libelle = models.CharField(max_length=100)

    pays = models.ManyToManyField(
        "Pays",
        related_name="types_identification",
        blank=True,
    )

    regex_validation = models.CharField(
        max_length=255,
        blank=True,
        help_text="Expression régulière permettant de reconnaître le format."
    )
    
    algorithme_controle = models.CharField(
        max_length=100,
        blank=True,
        help_text="Nom de l'algorithme de contrôle si nécessaire."
    )
    
    priorite = models.PositiveSmallIntegerField(
        default=100,
        help_text="Ordre de reconnaissance lorsque plusieurs types sont possibles."
    )
    
    masque_saisie = models.CharField(
        max_length=50,
        blank=True,
    )

    placeholder = models.CharField(
        max_length=100,
        blank=True,
    )
    
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ["libelle"]
        verbose_name = "Type d'identification"
        verbose_name_plural = "Types d'identification"

    def __str__(self):
        return self.code