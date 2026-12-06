# AL-26 — PersonneJournal (manquant local) + cahier cours V0

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("personnes", "0023_profil_langues_m2m"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="PersonneJournal",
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
                ("texte", models.TextField()),
                ("cree_le", models.DateTimeField(blank=True, null=True)),
                ("ancienne_note", models.BooleanField(default=False)),
                (
                    "auteur",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="journaux_personnes",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "personne",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="journal",
                        to="personnes.personne",
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="SeanceCoursLinguAmigo",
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
                ("date_seance", models.DateField()),
                ("numero", models.PositiveIntegerField(blank=True, null=True)),
                ("libelle", models.CharField(blank=True, max_length=120)),
                ("duree_quarts_heure", models.PositiveSmallIntegerField(default=1)),
                ("cree_le", models.DateTimeField(auto_now_add=True)),
                (
                    "profil",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="seances_cours",
                        to="personnes.profillinguamigo",
                    ),
                ),
            ],
            options={
                "verbose_name": "Séance cours LinguAmigo",
                "verbose_name_plural": "Séances cours LinguAmigo",
                "ordering": ["-date_seance", "-pk"],
            },
        ),
    ]
