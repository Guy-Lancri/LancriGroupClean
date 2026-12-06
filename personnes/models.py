from django.db import models
from django.conf import settings
import unicodedata
import re

def normaliser_nom(valeur):
    valeur = unicodedata.normalize("NFKD", valeur)
    valeur = valeur.encode("ascii", "ignore").decode("ascii")
    valeur = valeur.lower()
    valeur = re.sub(r"[^a-z0-9 ]", "", valeur)
    valeur = re.sub(r"\s+", ".", valeur.strip())
    return valeur

class Personne(models.Model):

    TYPE_CHOICES = [
        ("PP", "Personne Physique"),
        ("SOC", "Société"),
    ]

    type_personne = models.CharField(
        max_length=3,
        choices=TYPE_CHOICES,
        default="PP",
        db_index=True,
    )

    LANGUE_CHOICES = [
        ("fr", "Français"),
        ("es", "Espagnol"),
        ("nl", "Néerlandais"),
        ("de", "Allemand"),
        ("en", "Anglais"),
        ("pt", "Portugais"),
        ("it", "Italien"),
    ]
    reference = models.PositiveIntegerField(
        unique=True,
        null=True,
        blank=True,
        editable=False,
    )
    
    nom = models.CharField(max_length=255)
    prenom = models.CharField(max_length=255, blank=True)
    
    CIVILITES = [
        ("M", "Monsieur"),
        ("MME", "Madame"),        
    ]

    civilite = models.CharField(
        max_length=3,
        choices=CIVILITES,
        blank=True,
    )

    date_naissance = models.DateField(null=True, blank=True)
    
    identifiant_officiel = models.CharField(
        max_length=30,
        blank=True,
    )
    
    forme_juridique = models.CharField(max_length=20, blank=True)

    pays_residence = models.ForeignKey(
        "referentiels.Pays",
        on_delete=models.PROTECT,
        related_name="personnes_residence",
        null=True,
        blank=True,
    )
    pays_adresse = models.ForeignKey(
        "referentiels.Pays",
        on_delete=models.PROTECT,
        related_name="personnes_adresse",
        null=True,
        blank=True,
    )
    ville = models.CharField(max_length=100)
    rue = models.CharField(max_length=255, blank=True)

    numero = models.CharField(max_length=20, blank=True)

    boite = models.CharField(max_length=20, blank=True)

    code_postal = models.CharField(max_length=20, blank=True)

    province = models.CharField(max_length=100, blank=True)

    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=50, blank=True)
    
    email_reception_documents = models.EmailField(
    "E-mail de réception des documents",
    unique=True,
    blank=True,
    null=True,
    editable=False,
)

    langue_communication = models.ForeignKey(
        "referentiels.Langue",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="personnes_langue",
    )

    STATUT_CHOICES = [
        ("EN_COURS", "🔵 En cours"),
        ("ACTIF", "🟢 Actif"),
        ("EN_ATTENTE", "🟡 En attente"),
        ("BLOQUE", "🔴 Bloqué"),
        ("ARCHIVE", "⚫ Archivé"),
    ]

    statut = models.CharField(
        max_length=10,
        choices=STATUT_CHOICES,
        default="EN_COURS",
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        if self.reference is None:
            from personnes.services import obtenir_prochaine_reference
            self.reference = obtenir_prochaine_reference("PERSONNE")

        if not self.email_reception_documents:
            prenom = normaliser_nom(self.prenom)
            nom = normaliser_nom(self.nom)

            self.email_reception_documents = (
                f"{prenom}.{nom}{self.reference}@invoicebox.fr"
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nom} {self.prenom}".strip()


class PersonneRole(models.Model):
    # TODO(futur): brancher la sélection Rôles sur la fiche (indépendant des Branches).

    ROLE_CHOICES = [
        ("FOURNISSEUR", "Fournisseur"),
        ("CLIENT", "Client"),
        ("ARCHITECTE", "Architecte"),
        ("ARTISAN", "Artisan"),
        ("PARTENAIRE", "Partenaire"),
        ("PROPRIETAIRE", "Propriétaire"),
    ]

    EVALUATION_CHOICES = [
        ("VERT", "🟢 Bon"),
        ("ORANGE", "🟠 Moyen"),
        ("ROUGE", "🔴 Mauvais"),
    ]

    personne = models.ForeignKey(
        "personnes.Personne",
        on_delete=models.CASCADE,
        related_name="roles"
    )

    role = models.CharField(
        max_length=30,
        choices=ROLE_CHOICES
    )

    evaluation_role = models.CharField(
        max_length=10,
        choices=EVALUATION_CHOICES,
        default="VERT"
    )

    note = models.TextField(blank=True)

    date_evaluation = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.personne} - {self.role}"

        if self.reference is None:
            self.reference = Compteur.prochain_numero("PERSONNE")

        super().save(*args, **kwargs)
        return f"{self.personne} - {self.role}"


class PersonneSociete(models.Model):
    """
    Rattachement Personne → Branche LancriGroup (modèle Societe).
    Vocabulaire UI / CDC : « Branches » — distinct du groupe Django auth
    « Administrateurs LancriGroup ».
    """

    personne = models.ForeignKey(
        "personnes.Personne",
        on_delete=models.CASCADE,
        related_name="rattachements_branches",
    )
    # Societe = Branche LancriGroup (LGJA, Dépensier, Conciergerie, …)
    societe = models.ForeignKey(
        "societes.Societe",
        on_delete=models.CASCADE,
        related_name="rattachements_personnes",
    )

    # Détail métier optionnel pour l’instant ; UI fiche = cases Branches seules.
    # TODO(futur): éditer fonction / dates par branche sur la fiche.
    fonction = models.CharField(max_length=100, blank=True, default="")
    statut_relation = models.CharField(max_length=10, default="ACTIF")
    date_debut = models.DateField(null=True, blank=True)
    date_fin = models.DateField(null=True, blank=True)
    commentaire = models.TextField(blank=True)

    class Meta:
        verbose_name = "Rattachement Branche"
        verbose_name_plural = "Rattachements Branches"
        constraints = [
            models.UniqueConstraint(
                fields=["personne", "societe"],
                name="uniq_personne_branche",
            ),
        ]

    def __str__(self):
        return f"{self.personne} → {self.societe}"

    @property
    def branche(self):
        """Alias vocabulaire officiel : Branche = Societe."""
        return self.societe


class AccesUtilisateur(models.Model):
    # Point d’extension : droits plateforme via PersonneSociete (pas le groupe auth).
    # TODO(futur): brancher AccesUtilisateur / modules (ex. LA) depuis ce lien.
    personne_societe = models.ForeignKey(
        "personnes.PersonneSociete",
        on_delete=models.CASCADE,
        related_name="acces_utilisateurs",
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    role = models.CharField(max_length=50)
    statut_compte = models.CharField(max_length=20, default="EN_ATTENTE")


class ProfilLinguAmigo(models.Model):
    """
    Persistance minimale profil LA liée à Personne.
    langues_a_apprendre = une ou plusieurs langues (hors communication).
    """

    personne = models.OneToOneField(
        "personnes.Personne",
        on_delete=models.CASCADE,
        related_name="profil_linguamigo",
    )
    # Ancien champ mono-langue (conservé nullable le temps de migration).
    langue_a_apprendre = models.ForeignKey(
        "referentiels.Langue",
        on_delete=models.PROTECT,
        related_name="profils_linguamigo_apprendre",
        null=True,
        blank=True,
    )
    langues_a_apprendre = models.ManyToManyField(
        "referentiels.Langue",
        blank=True,
        related_name="profils_la_langues",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Profil LinguAmigo"
        verbose_name_plural = "Profils LinguAmigo"

    def __str__(self):
        codes = list(self.langues_a_apprendre.values_list("code", flat=True))
        if not codes and self.langue_a_apprendre_id:
            codes = [self.langue_a_apprendre.code]
        return f"LA · {self.personne} → {', '.join(codes) or '—'}"


class PersonneJournal(models.Model):
    personne = models.ForeignKey(
        "personnes.Personne",
        on_delete=models.CASCADE,
        related_name="journal",
    )
    texte = models.TextField()
    cree_le = models.DateTimeField(null=True, blank=True)
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="journaux_personnes",
    )
    ancienne_note = models.BooleanField(default=False)

    def mention(self):
        if self.ancienne_note or self.cree_le is None:
            return "Ancienne note · date inconnue"
        return ""


class ObjectifLangueLinguAmigo(models.Model):
    """
    Objectifs d'entretien (points 0 / 1 / 3) — côté professeur, par langue apprise.
    Pas dans le formulaire admin identité client.
    """

    SOURCE_ORAL = "oral"
    SOURCE_SAISIE = "saisie"
    SOURCE_MIXTE = "mixte"
    SOURCE_CHOICES = (
        (SOURCE_ORAL, "Oral"),
        (SOURCE_SAISIE, "Saisie"),
        (SOURCE_MIXTE, "Mixte (oral + écrit)"),
    )

    profil = models.ForeignKey(
        ProfilLinguAmigo,
        on_delete=models.CASCADE,
        related_name="objectifs_langue",
    )
    langue = models.ForeignKey(
        "referentiels.Langue",
        on_delete=models.PROTECT,
        related_name="objectifs_linguamigo",
    )
    but = models.TextField(blank=True)  # point 0
    besoin_concret = models.TextField(blank=True)  # point 1
    centres_interet = models.TextField(blank=True)  # point 3
    capture_le = models.DateTimeField(null=True, blank=True)
    source = models.CharField(
        max_length=16,
        choices=SOURCE_CHOICES,
        default=SOURCE_SAISIE,
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Objectif langue LinguAmigo"
        verbose_name_plural = "Objectifs langue LinguAmigo"
        constraints = [
            models.UniqueConstraint(
                fields=["profil", "langue"],
                name="uniq_objectif_profil_langue",
            ),
        ]

    def __str__(self):
        return f"Objectifs · {self.profil.personne} → {self.langue}"


class SeanceCoursLinguAmigo(models.Model):
    """
    Cahier de suivi de cours V0 (AL-26) — lié au profil LA.
    duree_quarts_heure : 1 = ¼ h, 2 = ½ h, etc.
    langue : interne / staff seulement (pas visible client).
    """

    profil = models.ForeignKey(
        ProfilLinguAmigo,
        on_delete=models.CASCADE,
        related_name="seances_cours",
    )
    langue = models.ForeignKey(
        "referentiels.Langue",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="seances_cours_linguamigo",
        help_text="Langue à apprendre de la séance (interne / staff).",
    )
    date_seance = models.DateField()
    numero = models.PositiveIntegerField(null=True, blank=True)
    niveau = models.CharField(max_length=40, blank=True)
    libelle = models.CharField(max_length=120, blank=True)
    duree_quarts_heure = models.PositiveSmallIntegerField(default=1)
    valide = models.BooleanField(default=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    # Point 2 — observations pédagogiques (côté professeur uniquement)
    obs_comprehension = models.TextField(blank=True)
    obs_production = models.TextField(blank=True)
    obs_prononciation = models.TextField(blank=True)
    obs_temps = models.TextField(blank=True)
    obs_aides = models.TextField(blank=True)
    obs_rappel = models.TextField(blank=True)
    obs_source = models.CharField(
        max_length=16,
        choices=ObjectifLangueLinguAmigo.SOURCE_CHOICES,
        default=ObjectifLangueLinguAmigo.SOURCE_SAISIE,
        blank=True,
    )
    obs_capture_le = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Séance cours LinguAmigo"
        verbose_name_plural = "Séances cours LinguAmigo"
        ordering = ["-date_seance", "-pk"]

    def a_observations(self):
        return any(
            [
                self.obs_comprehension,
                self.obs_production,
                self.obs_prononciation,
                self.obs_temps,
                self.obs_aides,
                self.obs_rappel,
            ]
        )

    def duree_label(self):
        q = self.duree_quarts_heure or 0
        if q <= 0:
            return "—"
        if q % 4 == 0:
            h = q // 4
            return f"{h} h" if h > 1 else "1 h"
        if q == 1:
            return "¼ h"
        if q == 2:
            return "½ h"
        if q == 3:
            return "¾ h"
        return f"{q}/4 h"

    def __str__(self):
        parts = [str(self.date_seance)]
        if self.numero:
            parts.append(f"n°{self.numero}")
        if self.niveau:
            parts.append(self.niveau)
        elif self.libelle:
            parts.append(self.libelle)
        parts.append(self.duree_label())
        return " · ".join(parts)


def journal_pour_affichage(personne, plus_recent_en_haut=True):
    dates = personne.journal.exclude(cree_le=None)
    sans_date = personne.journal.filter(cree_le=None)
    if plus_recent_en_haut:
        dates = dates.order_by("-cree_le", "-pk")
    else:
        dates = dates.order_by("cree_le", "pk")
    return list(dates) + list(sans_date.order_by("pk"))


def reprendre_note_ancienne(personne):
    texte = (personne.notes or "").strip()
    if not texte:
        return None
    existant = personne.journal.filter(ancienne_note=True, texte=texte).first()
    if existant:
        return existant
    return personne.journal.create(
        texte=texte,
        cree_le=None,
        ancienne_note=True,
    )