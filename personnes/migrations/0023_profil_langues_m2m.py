# Miroir AL-25 UX — multi langues à apprendre (M2M).

import django.db.models.deletion
from django.db import migrations, models


def copier_fk_vers_m2m(apps, schema_editor):
    Profil = apps.get_model("personnes", "ProfilLinguAmigo")
    for profil in Profil.objects.exclude(langue_a_apprendre=None):
        profil.langues_a_apprendre.add(profil.langue_a_apprendre_id)


class Migration(migrations.Migration):

    dependencies = [
        ("personnes", "0022_profil_linguamigo"),
        ("referentiels", "0009_pays_prefixe_tel"),
    ]

    operations = [
        migrations.AlterField(
            model_name="profillinguamigo",
            name="langue_a_apprendre",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="profils_linguamigo_apprendre",
                to="referentiels.langue",
            ),
        ),
        migrations.AddField(
            model_name="profillinguamigo",
            name="langues_a_apprendre",
            field=models.ManyToManyField(
                blank=True,
                related_name="profils_la_langues",
                to="referentiels.langue",
            ),
        ),
        migrations.RunPython(copier_fk_vers_m2m, migrations.RunPython.noop),
    ]
