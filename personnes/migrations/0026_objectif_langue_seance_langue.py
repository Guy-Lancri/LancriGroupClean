from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("referentiels", "0009_pays_prefixe_tel"),
        ("personnes", "0025_seance_niveau_valide"),
    ]

    operations = [
        migrations.CreateModel(
            name="ObjectifLangueLinguAmigo",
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
                ("but", models.TextField(blank=True)),
                ("besoin_concret", models.TextField(blank=True)),
                ("centres_interet", models.TextField(blank=True)),
                ("capture_le", models.DateTimeField(blank=True, null=True)),
                (
                    "source",
                    models.CharField(
                        choices=[("oral", "Oral"), ("saisie", "Saisie")],
                        default="saisie",
                        max_length=16,
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "langue",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="objectifs_linguamigo",
                        to="referentiels.langue",
                    ),
                ),
                (
                    "profil",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="objectifs_langue",
                        to="personnes.profillinguamigo",
                    ),
                ),
            ],
            options={
                "verbose_name": "Objectif langue LinguAmigo",
                "verbose_name_plural": "Objectifs langue LinguAmigo",
            },
        ),
        migrations.AddField(
            model_name="seancecourslinguamigo",
            name="langue",
            field=models.ForeignKey(
                blank=True,
                help_text="Langue à apprendre de la séance (interne / staff).",
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="seances_cours_linguamigo",
                to="referentiels.langue",
            ),
        ),
        migrations.AddConstraint(
            model_name="objectiflanguelinguamigo",
            constraint=models.UniqueConstraint(
                fields=("profil", "langue"),
                name="uniq_objectif_profil_langue",
            ),
        ),
    ]
