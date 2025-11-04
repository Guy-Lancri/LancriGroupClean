# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : depensier/management/commands/import_vrac_pdfs.py
#   Auteur      : Nathalie (pour Guy)
#   Ticket      : 3.4.5 — Import “vrac” (20 achats)
#   Version     : v1.0
#   Créé le     : 23-10-2025 🕓 21h03 (Europe/Madrid)
#   Description : Importe jusqu’à 20 PDF d’un dossier comme
#                 20 Dépenses (montant=0, cat/magasin vides) + 1 Justificatif/pdf
#   Usage       : python manage.py import_vrac_pdfs --societe vistia --folder "C:\path\to\vrac"
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\management\commands\import_vrac_pdfs.py
# ====================================================

import re
from pathlib import Path
from datetime import datetime
from django.core.files.base import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from depensier.models import Depense, Justificatif

DATE_PATTERN = re.compile(r"(\d{8})")  # ex: 20250415

def parse_date_from_name(name: str):
    m = DATE_PATTERN.search(name)
    if not m:
        return None
    try:
        return datetime.strptime(m.group(1), "%Y%m%d").date()
    except Exception:
        return None

class Command(BaseCommand):
    help = "Importe jusqu’à 20 PDF du dossier comme Dépenses + Justificatifs"

    def add_arguments(self, parser):
        parser.add_argument("--societe", required=True, help="societe_slug (ex: vistia)")
        parser.add_argument("--folder", required=True, help="Dossier contenant les PDF (ex: C:\\Users\\Guy\\vrac)")
        parser.add_argument("--limit", type=int, default=20, help="Nombre de fichiers à importer (défaut: 20)")

    @transaction.atomic
    def handle(self, *args, **opts):
        slug = (opts["societe"] or "").strip()
        folder = Path(opts["folder"])
        limit = int(opts["limit"] or 20)

        if not slug:
            raise CommandError("Paramètre --societe obligatoire.")
        if not folder.exists() or not folder.is_dir():
            raise CommandError(f"Dossier introuvable: {folder}")

        # Liste triée de PDF
        pdfs = sorted([p for p in folder.rglob("*.pdf") if p.is_file()])[:limit]
        if not pdfs:
            raise CommandError(f"Aucun PDF trouvé dans: {folder}")

        created = 0
        for pdf in pdfs:
            # Détermine la date à partir du nom, sinon aujourd’hui
            d = parse_date_from_name(pdf.name) or datetime.now().date()

            dep = Depense.objects.create(
                societe_slug=slug,
                date=d,
                montant_total=0,     # Montant inconnu → 0 par défaut (manuel plus tard)
                commentaire=f"Import vrac: {pdf.name}",
                # categorie, magasin laissent NULL/vides
            )

            # Attache le justificatif PDF
            justif = Justificatif(
                depense=dep,
                langue="fr",          # par défaut (ajustable ensuite)
                est_original=True,
                note="Import automatique (vrac)"
            )
            with pdf.open("rb") as f:
                justif.fichier.save(pdf.name, File(f), save=True)

            created += 1
            self.stdout.write(self.style.SUCCESS(f"OK: {dep.id} • {pdf.name}"))

        self.stdout.write(self.style.MIGRATE_HEADING(f"Import terminé: {created} dépenses créées."))
