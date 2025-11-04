# ====================================================
#   Projet      : LancriGroup
#   Module      : Config (racine)
#   Fichier     : settings.py
#   Auteur      : Guy
#   Ticket      : 3.4.2 / SECURITE 
#   Version     : v1.3
#   Dernière modif : 30-09-2025
#   Description : Paramètres principaux du projet (auto-login dev)
# ====================================================

DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

ROOT_URLCONF = "config.urls"

DEV_AUTOLOGIN = True  # mettre False pour désactiver

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "depensier",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "config.middleware.DevAutoLoginMiddleware",  # auto-login dev
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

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
# ===== GOOGLE DOCUMENT AI =====
GCP_DOC_PROJECT = "lancrigroup"              # nom de ton projet Google Cloud
GCP_DOC_LOCATION = "eu"                      # région : "eu" ou "us"
GCP_DOC_PROCESSOR_INVOICE = "xxxxxxxxxxxx"   # ID du processeur (voir ci-dessous)
GOOGLE_APPLICATION_CREDENTIALS = r"C:\Users\Guy\LancriGroup\secrets\gcp_sa.json"
