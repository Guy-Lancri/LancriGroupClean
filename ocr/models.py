
# ====================================================
#   Projet      : LancriGroup
#   Module      : OCR / Passerelle WhatsApp
#   Fichier     : models.py
#   Auteur      : Nathalie (pour Guy / Bernard)
#   Ticket      : 3.4.5 — tests
#   Version     : v1.0
#   Créé le     : 03-11-2025 07h05 (Europe/Madrid) 🕓
#   Dernière modif : 03-11-2025 07h05 (Europe/Madrid) 🕓
#   Description : Journal des échanges WhatsApp (entrant/sortant) pour traçabilité
#   Chemin      : C:\Users\Guy\LancriGroup\ocr\models.py
# ====================================================

from django.db import models


class WhatsAppExchange(models.Model):
    """Journal minimal des messages/accusés liés à la passerelle WhatsApp ↔ OCR."""
    DIR_IN  = "IN"
    DIR_OUT = "OUT"
    DIRECTION_CHOICES = (
        (DIR_IN, "IN"),
        (DIR_OUT, "OUT"),
    )

    KIND_PHOTO   = "PHOTO"    # média entrant (photo/PDF)
    KIND_COMMAND = "COMMAND"  # AIDE / STATUT / STOP
    KIND_ACK     = "ACK"      # “Bien reçu — en cours”
    KIND_REPLY   = "REPLY"    # message sortant final
    KIND_CHOICES = (
        (KIND_PHOTO, "PHOTO"),
        (KIND_COMMAND, "COMMAND"),
        (KIND_ACK, "ACK"),
        (KIND_REPLY, "REPLY"),
    )

    ST_OK        = "OK"
    ST_INCOMP    = "INCOMPLETE"
    ST_DUP       = "DUPLICATE"
    ST_FAIL      = "OCR_FAIL"
    ST_NONE      = "NONE"     # sans statut spécifique
    STATUS_CHOICES = (
        (ST_OK, "OK"),
        (ST_INCOMP, "INCOMPLETE"),
        (ST_DUP, "DUPLICATE"),
        (ST_FAIL, "OCR_FAIL"),
        (ST_NONE, "NONE"),
    )

    created_at   = models.DateTimeField(auto_now_add=True)
    phone        = models.CharField(max_length=32, db_index=True)
    language     = models.CharField(max_length=2, blank=True, null=True)  # "FR" / "ES"
    direction    = models.CharField(max_length=3, choices=DIRECTION_CHOICES)
    kind         = models.CharField(max_length=10, choices=KIND_CHOICES)
    status       = models.CharField(max_length=12, choices=STATUS_CHOICES, default=ST_NONE)

    file_hash    = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    expense_id   = models.CharField(max_length=64, blank=True, null=True)
    message_text = models.TextField(blank=True, null=True)  # contenu court envoyé (si sortant)
    link         = models.URLField(blank=True, null=True)   # lien vers dépense (si PDF / détail)

    meta         = models.JSONField(default=dict, blank=True)  # infos libres (OCR, headers, etc.)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["phone", "created_at"]),
            models.Index(fields=["file_hash"]),
        ]

    def __str__(self) -> str:
        return f"[{self.created_at:%Y-%m-%d %H:%M}] {self.direction}/{self.kind} {self.status} {self.phone}"
