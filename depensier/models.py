# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : models.py
#   Auteur      : Guy (MAJ Nathalie)
#   Ticket      : 3.4.5 — tests
#   Version     : v3.7
#   Créé le     : 18-10-2025 10h12 (Europe/Madrid)
#   Dernière modif : 31-10-2025 🕓 10h48 (Europe/Madrid)
#   Description : Modèles V3 (Catégorie, Magasin, Dépense + Lignes, Justificatif)
#                 + Numérotation séquentielle 6 chiffres par société (numero_achat)
#                 + Portes : Annulé / NC (retour_de) + Anti-doublon OCR (sha256)
#                 + Justificatif.source (aligné template) + C1 PorteEtat
#                 + Portes POSÉES : sous-slugs multiples, prix de revient, lien devis
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\models.py
# ====================================================

from django.db import models, transaction, IntegrityError
from django.db.models import Q
from django.core.validators import MinValueValidator
from django.utils.text import slugify
import hashlib

# ----------------------------------------------------
# Catégories (hiérarchie n niveaux)
# ----------------------------------------------------
class Categorie(models.Model):
    nom = models.CharField(max_length=120)
    parent = models.ForeignKey(
        "self", null=True, blank=True, related_name="enfants", on_delete=models.PROTECT
    )
    slug = models.SlugField(max_length=140, unique=True, blank=True)

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ["parent__nom", "nom"]
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["parent", "nom"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = self.nom if not self.parent else f"{self.parent.slug}-{self.nom}"
            self.slug = slugify(base)[:140]
        super().save(*args, **kwargs)

    def get_path_display(self) -> str:
        chain = []
        node = self
        while node:
            chain.append(node.nom)
            node = node.parent
        return " > ".join(reversed(chain))

    def __str__(self):
        return self.get_path_display()


# ----------------------------------------------------
# Magasins / Fournisseurs
# ----------------------------------------------------
class Magasin(models.Model):
    # --- Contexte multi-sociétés
    societe_slug = models.SlugField(max_length=60, blank=True, null=True, db_index=True)

    # --- Identité de base
    nom = models.CharField(max_length=160)
    nif = models.CharField("NIF / TVA", max_length=40, blank=True)
    siret = models.CharField("SIRET / ID Fiscal", max_length=40, blank=True)
    representant = models.CharField("Représentant légal", max_length=120, blank=True)

    # --- Coordonnées
    adresse = models.CharField(max_length=200, blank=True)
    ville = models.CharField(max_length=80, blank=True)
    code_postal = models.CharField(max_length=20, blank=True)
    pays = models.CharField(max_length=80, blank=True)
    telephone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    site_web = models.URLField(blank=True)

    # --- Mentions légales / Facturation
    mentions_legales = models.TextField(
        blank=True,
        help_text="Texte complet des mentions figurant sur facture (raison sociale, capital, RCS, etc.)"
    )

    # --- Dates & traçabilité
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Magasin / Fournisseur"
        verbose_name_plural = "Magasins / Fournisseurs"
        ordering = ["nom"]
        indexes = [
            models.Index(fields=["societe_slug", "nom"]),
            models.Index(fields=["nif"]),
            models.Index(fields=["siret"]),
            models.Index(fields=["ville"]),
        ]

    def __str__(self):
        city = f" ({self.ville})" if self.ville else ""
        return f"{self.nom}{city}"


# ----------------------------------------------------
# Dépense (parent)
# ----------------------------------------------------
class Depense(models.Model):
    class ModePaiement(models.TextChoices):
        CB = "CB", "Carte"
        CASH = "CASH", "Espèces"
        VIREMENT = "VIR", "Virement"
        CHEQUE = "CHQ", "Chèque"
        AUTRE = "AUTRE", "Autre"

    # --- Contexte
    societe_slug = models.SlugField(max_length=60, blank=True)
    # PORTE : sous-slugs multiples (chantiers sous un client)
    sous_slug = models.SlugField(max_length=60, blank=True, db_index=True)

    # --- Référence interne
    numero_achat = models.CharField(max_length=6, blank=True, db_index=True)
    devis_code = models.CharField(max_length=40, blank=True, db_index=True)  # PORTE : lien Devis (code/référence)

    # --- Données principales
    date = models.DateField()
    magasin = models.ForeignKey(Magasin, null=True, blank=True, on_delete=models.PROTECT)
    categorie = models.ForeignKey(
        Categorie, null=True, blank=True, on_delete=models.PROTECT,
        help_text="Catégorie globale (ex : Commission)"
    )
    commentaire = models.CharField(max_length=240, blank=True)

    montant_total = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    mode_paiement = models.CharField(
        max_length=6, choices=ModePaiement.choices, default=ModePaiement.CB
    )

    # ====== PORTES ======
    # A. Statuts d'annulation / retour
    annulee = models.BooleanField(default=False)
    MOTIFS = [
        ("ERR", "Achat erroné"),
        ("DBL", "Doublon"),
        ("MNT", "Mauvais montant"),
        ("MAG", "Mauvais magasin"),
        ("OCR", "Test OCR"),
        ("VOC", "Ajout d'une note vocale"),
        ("AUT", "Autre…"),
    ]
    motif_annulation = models.CharField(max_length=4, choices=MOTIFS, blank=True, default="")
    retour_de = models.ForeignKey(
        "self", null=True, blank=True, related_name="retours", on_delete=models.SET_NULL
    )

    # B. PORTE prix de revient (prévu / réel) — champs neutres, non activés
    heures_prevues = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    taux_horaire_cible = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    heures_reelles = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    # Traçabilité
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Dépense"
        verbose_name_plural = "Dépenses"
        ordering = ["-date", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["societe_slug", "numero_achat"],
                name="uniq_numero_achat_par_societe",
                condition=~models.Q(numero_achat=""),
            )
        ]
        indexes = [
            models.Index(fields=["date"]),
            models.Index(fields=["societe_slug", "date"]),
            models.Index(fields=["magasin"]),
            models.Index(fields=["categorie"]),
            models.Index(fields=["societe_slug", "numero_achat"]),
            models.Index(fields=["societe_slug", "sous_slug"]),   # PORTE index sous-slug
            models.Index(fields=["devis_code"]),                  # PORTE index lien devis
        ]

    def _next_numero_achat(self) -> str:
        qs = (
            Depense.objects
            .filter(societe_slug=self.societe_slug)
            .exclude(numero_achat="")
            .only("numero_achat")
            .order_by("-numero_achat")
        )
        last = qs.first()
        if not last:
            nxt = 1
        else:
            try:
                nxt = int(last.numero_achat) + 1
            except (TypeError, ValueError):
                nxt = 1
        return str(nxt).zfill(6)

    def save(self, *args, **kwargs):
        creating = self.pk is None
        if creating and not self.numero_achat:
            attempts = 3
            last_exc = None
            for _ in range(attempts):
                try:
                    with transaction.atomic():
                        self.numero_achat = self._next_numero_achat()
                        return super().save(*args, **kwargs)
                except IntegrityError as e:
                    last_exc = e
                    continue
            raise last_exc
        return super().save(*args, **kwargs)

    # ====== Aides UI ======
    @property
    def is_nc(self):
        return self.retour_de_id is not None

    @property
    def montant_effectif(self):
        return 0 if self.annulee else (self.montant_total or 0)

    @property
    def total_lignes(self):
        agg = self.lignes.aggregate(s=models.Sum("total"))
        return agg["s"] or 0

    def __str__(self):
        mag = self.magasin.nom if self.magasin else "—"
        return f"{self.date} • {mag} • {self.montant_total:.2f}€"


# ----------------------------------------------------
# Lignes de dépense
# ----------------------------------------------------
class DepenseLigne(models.Model):
    depense = models.ForeignKey(Depense, related_name="lignes", on_delete=models.CASCADE)
    libelle = models.CharField(max_length=160)
    categorie = models.ForeignKey(
        Categorie, null=True, blank=True, on_delete=models.PROTECT,
        help_text="Sous-catégorie (ex : Alimentaire > Saucisse)"
    )
    quantite = models.DecimalField(max_digits=10, decimal_places=3, default=1, validators=[MinValueValidator(0)])
    unite = models.CharField(max_length=20, blank=True, help_text="ex : kg, L, u")
    prix_unitaire = models.DecimalField(max_digits=12, decimal_places=4, validators=[MinValueValidator(0)])
    total = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        verbose_name = "Ligne de dépense"
        verbose_name_plural = "Lignes de dépense"
        ordering = ["id"]
        indexes = [
            models.Index(fields=["depense"]),
            models.Index(fields=["categorie"]),
        ]

    def __str__(self):
        return f"{self.libelle} • {self.total:.2f}€"


# ----------------------------------------------------
# Justificatif (pièce jointe)
# ----------------------------------------------------
class Justificatif(models.Model):
    class Langue(models.TextChoices):
        FR = "fr", "Français"
        ES = "es", "Español"
        EN = "en", "English"
        DE = "de", "Deutsch"
        ZH = "zh", "中文"
        OTHER = "xx", "Autre"

    # Alignement avec template (_justificatif_row) et OCR
    class Source(models.TextChoices):
        OCR = "ocr", "OCR"
        MAIL = "mail", "Mail"
        WHATSAPP_PHOTO = "whatsapp_photo", "WhatsApp (photo)"
        WHATSAPP_TEXT = "whatsapp_text", "WhatsApp (texte)"
        WHATSAPP_VOCAL = "whatsapp_vocal", "WhatsApp (vocal)"
        SCAN = "scan", "Scan"
        NOTE_PAPIER = "note_papier", "Note papier"
        MANUEL = "manuel", "Manuel"

    depense = models.ForeignKey(Depense, related_name="justificatifs", on_delete=models.CASCADE)
    fichier = models.FileField(upload_to="depensier/justificatifs/%Y/%m/")
    langue = models.CharField(max_length=5, choices=Langue.choices, default=Langue.FR)
    est_original = models.BooleanField(default=False)
    note = models.CharField(max_length=200, blank=True)
    numero_interne = models.CharField(max_length=32, blank=True, db_index=True)
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.OCR)  # NEW
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Justificatif"
        verbose_name_plural = "Justificatifs"
        ordering = ["numero_interne", "created_at"]
        indexes = [
            models.Index(fields=["depense"]),
            models.Index(fields=["langue"]),
            models.Index(fields=["numero_interne"]),
            models.Index(fields=["source"]),
        ]

    def save(self, *args, **kwargs):
        if self.numero_interne and self.numero_interne.isdigit():
            self.numero_interne = self.numero_interne.zfill(6)
        super().save(*args, **kwargs)

    def __str__(self):
        t = "Original" if self.est_original else "Traduction"
        return f"{t} {self.langue} • {self.fichier.name.split('/')[-1]}"


# ====================================================
# OCR — FONDATIONS V1 (Justif brut + Brouillon)
# ====================================================
class Justif(models.Model):
    STATUT_CHOICES = [
        ("a_valider", "À valider"),
        ("ok", "OK"),
        ("revoir", "À revoir"),
        ("recu", "Reçu"),
        ("extrait", "Extrait"),
    ]
    SOURCE_CHOICES = [
        ("ocr", "OCR"),
        ("mail", "Mail"),
        ("whatsapp_photo", "WhatsApp (photo)"),
        ("whatsapp_text", "WhatsApp (texte)"),
        ("whatsapp_vocal", "WhatsApp (vocal)"),
        ("scan", "Scan"),
        ("note_papier", "Note papier"),
        ("manuel", "Manuel"),
    ]

    societe_slug = models.SlugField(max_length=60, blank=True, db_index=True)
    fichier = models.FileField(upload_to="depensier/ocr/%Y/%m/")
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="ocr")
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default="a_valider")
    ocr_json = models.JSONField(null=True, blank=True)
    raw_label = models.TextField(blank=True)
    lang_detectee = models.CharField(max_length=5, blank=True)
    received_at = models.DateTimeField(auto_now_add=True)

    # ====== Porte A (anti-doublon fichier) ======
    sha256 = models.CharField(max_length=64, blank=True, db_index=True)

    class Meta:
        verbose_name = "Justif (OCR brut)"
        verbose_name_plural = "Justifs (OCR bruts)"
        ordering = ["-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["societe_slug", "sha256"],
                name="uniq_sha256_par_societe",
                condition=~Q(sha256=""),
            ),
        ]
    indexes = [
        models.Index(fields=["societe_slug", "received_at"]),
    ]

    def __str__(self):
        return f"{self.source} • {self.fichier.name.split('/')[-1]}"

    # Empreinte du fichier (anti-doublon)
    def _compute_sha256(self):
        if not self.fichier:
            return ""
        h = hashlib.sha256()
        for chunk in self.fichier.chunks():
            h.update(chunk)
        return h.hexdigest()

    def save(self, *args, **kwargs):
        if self.fichier and not self.sha256:
            self.sha256 = self._compute_sha256()
        super().save(*args, **kwargs)


class BrouillonDepense(models.Model):
    societe_slug = models.SlugField(max_length=60, blank=True, db_index=True)
    justif = models.OneToOneField(Justif, related_name="brouillon", on_delete=models.CASCADE)
    fournisseur_nom = models.CharField(max_length=160, blank=True)
    payee_free_text = models.CharField(max_length=200, blank=True)
    montant_ttc = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    date_facture = models.DateField(null=True, blank=True)
    devise = models.CharField(max_length=3, default="EUR")
    raw_label = models.TextField(blank=True)
    lang_detectee = models.CharField(max_length=5, blank=True)
    confidence = models.IntegerField(default=0)
    needs_categorization = models.BooleanField(default=True)
    needs_translation = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Brouillon de dépense"
        verbose_name_plural = "Brouillons de dépense"
        ordering = ["-id"]
        indexes = [
            models.Index(fields=["societe_slug", "created_at"]),
        ]

    def __str__(self):
        mt = f"{self.montant_ttc:.2f}€" if self.montant_ttc is not None else "—"
        who = self.fournisseur_nom or self.payee_free_text or "inconnu"
        return f"Brouillon • {who} • {mt}"


# ----------------------------------------------------
# C1 — Modèle PorteEtat (journalisation open/close)
# ----------------------------------------------------
class PorteEtat(models.Model):
    societe_slug = models.SlugField(max_length=60, blank=True, db_index=True)
    nom_porte = models.CharField(max_length=80)
    etat = models.CharField(max_length=20, blank=True)          # ex: "open" / "close" / "warn"
    ouvert = models.BooleanField(null=True, blank=True)         # True/False si pertinent
    ferme = models.BooleanField(null=True, blank=True)          # True/False si pertinent
    document_id = models.CharField(max_length=64, blank=True)   # id logique (dossier/doc)

    created_at = models.DateTimeField(auto_now_add=True)
    changed_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Porte — État"
        verbose_name_plural = "Portes — États"
        ordering = ["-changed_at", "-id"]
        indexes = [
            models.Index(fields=["societe_slug", "nom_porte"]),
            models.Index(fields=["document_id"]),
        ]

    def __str__(self):
        e = self.etat or ("OUVERT" if self.ouvert else "FERMÉ" if self.ferme else "?")
        return f"{self.nom_porte} • {e}"
