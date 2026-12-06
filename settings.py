# ====================================================
#   Projet      : LancriGroup
#   Module      : Config (racine)
#   Fichier     : settings.py
#   Auteur      : Guy
#   Ticket      : 3.4.2 / SECURITE 
#   Version     : v1.3
#   Dernière modif : 30-09-2025
#   Description : Paramètres principaux du projet (auto-login dev)
#   Chemin      : C:\Users\Guy\LancriGroup\LancriGroup\settings.py
# ====================================================

from pathlib import Path

# ====================================================
# BASE
# ====================================================
BASE_DIR = Path(__file__).resolve().parent 

DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
SECRET_KEY = "dev-secret-key-change-later"

# ====================================================
# URL / STATIC
# ====================================================
ROOT_URLCONF = "config.urls"
STATIC_URL = "/static/"

# ====================================================
# DATABASE
# ====================================================
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# ====================================================
# APPS
# ====================================================
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "dashboard",
    "clients",
    "depensier",
    "compta",
    "societes",
    "personnes",
    "referentiels",
    "compteurs",
    "invoicebox",
]

# ====================================================
# MIDDLEWARE
# ====================================================
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "config.middleware.DevAutoLoginMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# ====================================================
# TEMPLATES
# ====================================================
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# ====================================================
# DEV
# ====================================================
DEV_AUTOLOGIN = True  # mettre False pour désactiver

# ====================================================
# GOOGLE DOCUMENT AI
# ====================================================
GCP_DOC_PROJECT = "lancrigroup"
GCP_DOC_LOCATION = "eu"
GCP_DOC_PROCESSOR_INVOICE = "8e8b1486671071d1"
GOOGLE_APPLICATION_CREDENTIALS = r"C:\Users\Guy\LancriGroup\secrets\gcp_sa.json"

# ====================================================
# WHATSAPP (ALERTES UNIQUEMENT)
# ====================================================
ULTRAMSG_INSTANCE_ID = "instance152057"
ULTRAMSG_TOKEN = "m6etvx4zp1h9fps"
IGNORE_SHA_FOR_TESTS = True

# ====================================================
# MEDIA (fichiers uploadés : justificatifs, OCR, etc.)
# ====================================================
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# ======================================
# GOOGLE DOCUMENT AI
# ======================================

DOCUMENT_AI = {
    "project_id": "388166857619",
    "location": "eu",
    "processors": {
        "invoice": "8e8b1486671071d1",
        "layout": "9cfa03521f4ceb17",
        "form": None,
    },
}