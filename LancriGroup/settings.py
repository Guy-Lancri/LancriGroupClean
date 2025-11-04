# ====================================================
#  Projet   : LancriGroup
#  Module   : Depensier
#  Fichier  : ** SETTING  LancriGroup ** 
#  Auteur   : Guy (MAJ Nathalie)
#  Ticket   : 3.4.5 / Inline Depense + Justificatif Auto + VA-01 hint_magasin
#             + 3.5 / OCR – Upload (fondations)
#             + C2 — Sécurité Webhooks (Mail / WhatsApp)
#  Version  : v2.7
#  Date     : 01-11-2025  🕓 9h30
#  Dernière modif : Nathalie
#  Chemin   : C:\Users\Guy\LancriGroup\LancriGroup\settings.py
# ====================================================

from pathlib import Path
import os  # <-- ajouté (A5)

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# ========= STATIC FILES =========
STATIC_URL = "/static/"
STATICFILES_DIRS = [
    BASE_DIR / "dashboard" / "static",
]
STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
]

# ✅ Chemin où collectstatic va regrouper tous les fichiers statiques
STATIC_ROOT = BASE_DIR / "staticfiles"

# ============================================

# Quick-start development settings - unsuitable for production
SECRET_KEY = 'django-insecure-*+o86%p8!z2i5x6w0qc$rakpd1ceti0%ro@qyw$+m@p#r&4!q('
DEBUG = True
ALLOWED_HOSTS = []

# ============================================

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'dashboard',      # TDB Holding
    'gestion_docs',   # Application documents
    'vistia',         # Application Vistia
    'societes',       # Socle multi-sociétés
    'contacts',
    'compta',         # Ticket 3.3
    # 'depenses',      # (ancien module, désactivé pour éviter conflits)
    'depensier',      # ✅ Ticket 3.4 — Dépensier
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'LancriGroup.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / "templates"],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'core.context_processors.societe_theme',
                'societes.context_processors.societe_theme',
            ],
        },
    },
]

WSGI_APPLICATION = 'LancriGroup.wsgi.application'

# ============================================

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'   # (on pourra passer en 'fr' plus tard si tu veux)
TIME_ZONE = 'UTC'         # (possible 'Europe/Madrid' si souhaité)
USE_I18N = True
USE_TZ = True

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ============================================
#  A5 — GOOGLE CLOUD (Document AI / Translate)
# ============================================
# Chemin de la clé de compte service (JSON)
GOOGLE_APPLICATION_CREDENTIALS = BASE_DIR / "secrets" / "gcp_sa.json"
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(GOOGLE_APPLICATION_CREDENTIALS)

# Identifiants/projets GCP (à compléter par Bernard/Guy)
GCP_PROJECT_ID = "VOTRE_PROJECT_ID"        # ex: "lancrigroup-123456"
GCP_LOCATION   = "eu"                      # "eu" ou "us" selon le processor
GCP_DOC_AI_PROCESSOR_ID = "PROCESSOR_ID"   # ex: "1234567890abcdef"
WEBHOOK_SHARED_TOKEN = "MonSecret123"

# ============================================
#  C2 — Sécurité Webhooks (Mail / WhatsApp)
# ============================================
# Mot secret (token) que tes webhooks doivent connaître pour être acceptés
# Tu peux changer "MonSecret123" pour n’importe quel mot de ton choix
INBOX_WEBHOOK_TOKEN = os.getenv("INBOX_WEBHOOK_TOKEN", "MonSecret123")

META_VERIFY_TOKEN = "A_DEFINIR_PAR_BERNARD"
WEBHOOK_SHARED_TOKEN = getattr(globals(), "WEBHOOK_SHARED_TOKEN", "A_DEFINIR_PAR_BERNARD")
