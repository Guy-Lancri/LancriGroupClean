# ====================================================
#   Projet   : LancriGroup
#   App      : depensier
#   Fichier  : 0034_add_montant_total_v3.py
#   Ticket   : 3.4.3 V3 — Dépensier (colonne montant_total)
#   Version  : v1.1
#   Date     : 18-10-2025 (Europe/Madrid)
#   Objet    : Ajout colonne montant_total + remplissage depuis montant (legacy)
#   Chemin   : C:\Users\Guy\LancriGroup\depensier\migrations\0034_add_montant_total_v3.py
# ====================================================
from django.db import migrations, models

def copy_legacy_montant_to_total(apps, schema_editor):
    connection = schema_editor.connection
    table = "depensier_depense"
    try:
        with connection.cursor() as cursor:
            has_montant = False
            try:
                cursor.execute(f"PRAGMA table_info({table})")
                cols = [row[1] for row in cursor.fetchall()]
                has_montant = "montant" in cols
            except Exception:
                has_montant = False

            if has_montant:
                cursor.execute(
                    f"UPDATE {table} SET montant_total = montant "
                    f"WHERE montant_total IS NULL"
                )
    except Exception:
        pass


class Migration(migrations.Migration):

    dependencies = [
        ("depensier", "0006_migrate_magasin_text_to_fk"),
    ]

    operations = [
        migrations.AddField(
            model_name="depense",
            name="montant_total",
            field=models.DecimalField(
                null=True, blank=True,
                max_digits=12, decimal_places=2,
                help_text="Montant total TTC (V3)",
            ),
        ),
        migrations.RunPython(copy_legacy_montant_to_total, migrations.RunPython.noop),
    ]
