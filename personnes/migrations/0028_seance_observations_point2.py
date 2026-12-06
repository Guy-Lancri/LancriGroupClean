from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("personnes", "0027_objectif_source_mixte"),
    ]

    operations = [
        migrations.AddField(
            model_name="seancecourslinguamigo",
            name="obs_aides",
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name="seancecourslinguamigo",
            name="obs_capture_le",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="seancecourslinguamigo",
            name="obs_comprehension",
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name="seancecourslinguamigo",
            name="obs_production",
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name="seancecourslinguamigo",
            name="obs_prononciation",
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name="seancecourslinguamigo",
            name="obs_rappel",
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name="seancecourslinguamigo",
            name="obs_source",
            field=models.CharField(
                blank=True,
                choices=[
                    ("oral", "Oral"),
                    ("saisie", "Saisie"),
                    ("mixte", "Mixte (oral + écrit)"),
                ],
                default="saisie",
                max_length=16,
            ),
        ),
        migrations.AddField(
            model_name="seancecourslinguamigo",
            name="obs_temps",
            field=models.TextField(blank=True),
        ),
    ]
