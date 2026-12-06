# Miroir AL-25 — dépendance locale = 0020 (pas 0021 LG-audit).

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("personnes", "0020_rattachement_branches_personne"),
        ("referentiels", "0009_pays_prefixe_tel"),
    ]

    operations = [
        migrations.CreateModel(
            name="ProfilLinguAmigo",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "langue_a_apprendre",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="profils_linguamigo_apprendre",
                        to="referentiels.langue",
                    ),
                ),
                (
                    "personne",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="profil_linguamigo",
                        to="personnes.personne",
                    ),
                ),
            ],
            options={
                "verbose_name": "Profil LinguAmigo",
                "verbose_name_plural": "Profils LinguAmigo",
            },
        ),
    ]
