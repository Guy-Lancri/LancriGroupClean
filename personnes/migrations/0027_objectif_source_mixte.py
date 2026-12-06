from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("personnes", "0026_objectif_langue_seance_langue"),
    ]

    operations = [
        migrations.AlterField(
            model_name="objectiflanguelinguamigo",
            name="source",
            field=models.CharField(
                choices=[
                    ("oral", "Oral"),
                    ("saisie", "Saisie"),
                    ("mixte", "Mixte (oral + écrit)"),
                ],
                default="saisie",
                max_length=16,
            ),
        ),
    ]
