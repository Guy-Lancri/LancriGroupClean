# ====================================================
#  Projet   : LancriGroup
#  Module   : Depensier
#  Fichier  : urls.py
#  Auteur   : Nathalie
#  Ticket   : 3.4.5 / Inline Dépense + Justificatif Auto + Webhooks OCR
#  Version  : v2.1
#  Dernière modif : 01-11-2025 🕓 12h10 (Europe/Madrid)
#  Description : Routage principal du module Dépensier (liste, inline, OCR, webhooks)
#  Chemin   : C:\Users\Guy\LancriGroup\depensier\urls.py
# ====================================================

from django.urls import path
from . import views

app_name = "depensier"

urlpatterns = [
    # === Liste / Home ===
    path("<slug:societe_slug>/", views.depensier_home, name="home"),
    path("<slug:societe_slug>/liste/", views.depensier_liste_simple, name="liste"),
    path("<slug:societe_slug>/depensier/annee/", views.depensier_annee, name="annee"),


    # === Inline Dépense / Justificatif / Magasin ===
    path("<slug:societe_slug>/inline/depense/create/", views.inline_depense_create, name="inline_depense_create"),
    path("<slug:societe_slug>/inline/justificatif/upload/", views.inline_justificatif_upload, name="inline_justificatif_upload"),
    path("<slug:societe_slug>/inline/magasin/create/", views.inline_magasin_create, name="inline_magasin_create"),

    # === VA-01 Hint Magasin ===
    path("<slug:societe_slug>/hint/magasin/<str:nom>/", views.hint_magasin, name="hint_magasin"),

    # === OCR Upload + Traduction ===
    path("<slug:societe_slug>/ocr/upload/", views.ocr_upload, name="ocr_upload"),
    path("<slug:societe_slug>/traduire/<int:depense_id>/<str:lang>/", views.traduire_justificatif, name="traduire_justificatif"),

    # === Webhooks (Mail / WhatsApp) ===
    path("<slug:societe_slug>/inbox/mail/", views.inbox_mail_webhook, name="inbox_mail_webhook"),
    path("<slug:societe_slug>/inbox/whatsapp/", views.inbox_whatsapp_webhook, name="inbox_whatsapp_webhook"),
]
