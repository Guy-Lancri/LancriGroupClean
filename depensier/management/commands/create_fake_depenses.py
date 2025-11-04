# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : depensier/management/commands/create_fake_depenses.py
#   Auteur      : Nathalie (pour Guy)
#   Ticket      : 3.4.5 — Génération manuelle 20 Achats Tests
#   Version     : v1.1 (fix champs modèle)
#   Dernière modif : 23-10-2025 🕓 23h59 (Europe/Madrid)
#   Description : Crée 20 dépenses factices avec magasins, montants, dates,
#                 numero_achat séquentiel 000001..000020, justificatif factice
#   Usage       : python manage.py create_fake_depenses --societe vistia
# ====================================================

import random
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.db import transaction

from depensier.models import Depense, Justificatif, Magasin

class Command(BaseCommand):
    help = "Crée 20 achats tests (magasin FK, numero_achat=000001..000020)."

    def add_arguments(self, parser):
        parser.add_argument("--societe", required=True, help="Slug société (ex: vistia)")

    @transaction.atomic
    def handle(self, *args, **options):
        slug = (options["societe"] or "").strip()
        if not slug:
            self.stdout.write(self.style.ERROR("Paramètre --societe obligatoire."))
            return

        magasins_noms = [
            "Leroy Merlin","Amazon","Bricomart","Castorama","Decathlon",
            "MediaMarkt","Brico Dépôt","Alcampo","Carrefour","Lidl",
            "Fnac","Conforama","Ikea","AliExpress","ToolStation",
            "Makita Store","OBI","ElectroWorld","Bauhaus","Würth"
        ]

        # Assure l’existence des magasins (FK)
        magasins = []
        for nom in magasins_noms:
            m, _ = Magasin.objects.get_or_create(nom=nom)
            magasins.append(m)

        debut = datetime(2025, 3, 1)
        fin   = datetime(2025, 10, 23)
        days_range = (fin - debut).days

        created = 0
        for i in range(1, 21):
            montant = round(random.uniform(8, 450), 2)
            d = (debut + timedelta(days=random.randint(0, days_range))).date()
            magasin = magasins[i-1]  # un magasin différent par ligne
            numero_achat = str(i).zfill(6)  # 000001..000020

            # Création de la dépense (le save() du modèle ne génère pas si numero_achat est déjà fourni)
            dep = Depense.objects.create(
                societe_slug=slug,
                numero_achat=numero_achat,
                date=d,
                magasin=magasin,
                categorie=None,
                commentaire=f"Achat test n°{i} — {magasin.nom}",
                montant_total=montant,
                # mode_paiement: valeur par défaut du modèle
            )

            # Justificatif factice (PDF minimal)
            pdf_bytes = b"%PDF-1.4\n% Fake PDF justificatif\n%%EOF\n"
            fake_pdf = ContentFile(pdf_bytes, name=f"justif_test_{i}.pdf")
            Justificatif.objects.create(
                depense=dep,
                langue="fr",
                est_original=True,
                fichier=fake_pdf,
                note=f"Justificatif test n°{i}"
            )

            created += 1
            self.stdout.write(self.style.SUCCESS(
                f"OK {i:02d} — {d} • {magasin.nom} • {montant:.2f}€ • n° {numero_achat}"
            ))

        self.stdout.write(self.style.MIGRATE_HEADING(f"{created} achats tests créés."))
