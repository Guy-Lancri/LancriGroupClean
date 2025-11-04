# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : tasks_mailocr.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — Automatisation OCR après réception e-mail
#   Version     : v1.0
#   Créé le     : 31-10-2025 🕓 10h27 (Europe/Madrid)
#   Description : Traite les fichiers reçus par mail_reader.py
#                 (OCR → création Dépense + Justificatif).
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\tasks_mailocr.py
# ====================================================

import django
import os
import sys
from pathlib import Path
from django.utils import timezone

# ========= Initialisation Django =========
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lancrigroup.settings")
django.setup()

from depensier.models import Depense, Justificatif, Justif, Magasin, Categorie
from google_services.document_ai import parse_invoice
from depensier.learning import suggestion_categorie
from depensier.categorisation import get_categorie_automatique

import hashlib

OCR_DIR = Path(BASE_DIR) / "media" / "ocr_inbox"


def process_ocr_files(societe_slug="default"):
    """
    Parcourt les fichiers reçus par mail_reader.py, applique l’OCR
    et crée automatiquement les dépenses correspondantes.
    """
    processed = 0
    OCR_DIR.mkdir(parents=True, exist_ok=True)

    for file_path in OCR_DIR.glob("*.*"):
        if not file_path.suffix.lower() in [".pdf", ".jpg", ".jpeg", ".png"]:
            continue

        # 0) Empreinte SHA-256
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        sha = hasher.hexdigest()
        if Justif.objects.filter(societe_slug=societe_slug, sha256=sha).exists():
            continue  # doublon

        # 1) Trace brute (Justif)
        j_brut = Justif.objects.create(
            societe_slug=societe_slug,
            fichier=str(file_path.relative_to(BASE_DIR / "media")),
            source="mail",
            statut="recu",
            sha256=sha,
        )

        # 2) Créer la dépense vide
        dep = Depense.objects.create(
            societe_slug=societe_slug,
            date=timezone.now().date(),
            montant_total=0,
            commentaire="Créée automatiquement via Mail OCR.",
        )

        # 3) Justificatif lié
        justif = Justificatif.objects.create(depense=dep, fichier=j_brut.fichier, est_original=True)

        # 4) Extraction OCR
        try:
            infos = parse_invoice(file_path)
            changed_fields = []
            debug_txt = ""

            if infos.get("montant"):
                dep.montant_total = float(infos["montant"])
                changed_fields.append("montant_total")

            if infos.get("date"):
                dep.date = infos["date"]
                changed_fields.append("date")

            if infos.get("magasin"):
                nom_mag = (infos["magasin"] or "")[:60]
                if nom_mag:
                    mag, _ = Magasin.objects.get_or_create(
                        societe_slug=societe_slug,
                        nom__iexact=nom_mag,
                        defaults={"nom": nom_mag},
                    )
                    dep.magasin = mag
                    changed_fields.append("magasin")

                    # Catégorisation automatique
                    cat_nom = get_categorie_automatique(nom_mag)
                    if cat_nom:
                        cat_obj, _ = Categorie.objects.get_or_create(nom=cat_nom)
                        dep.categorie = cat_obj
                        changed_fields.append("categorie")

                    # Suggestion mémoire
                    if not getattr(dep, "categorie", None):
                        cat_sugg, score, src = suggestion_categorie(
                            nom_mag, ocr_text=str(infos.get("raw_text", ""))
                        )
                        if cat_sugg and score >= 0.8:
                            cat_obj, _ = Categorie.objects.get_or_create(nom=cat_sugg)
                            dep.categorie = cat_obj
                            changed_fields.append("categorie")
                            debug_txt += f" | cat_auto={cat_sugg} ({int(score*100)}%, {src})"

            if changed_fields:
                dep.save(update_fields=changed_fields)

            j_brut.statut = "extrait"
            j_brut.raw_label = debug_txt
            j_brut.save(update_fields=["statut", "raw_label"])
            processed += 1

        except Exception as e:
            j_brut.statut = "erreur"
            j_brut.raw_label = str(e)
            j_brut.save(update_fields=["statut", "raw_label"])

    return processed


if __name__ == "__main__":
    n = process_ocr_files()
    print(f"{n} fichier(s) traités avec succès via Mail OCR.")
