from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("personnes", "0024_personnejournal_seancecours"),
    ]

    operations = [
        migrations.AddField(
            model_name="seancecourslinguamigo",
            name="niveau",
            field=models.CharField(blank=True, max_length=40),
        ),
        migrations.AddField(
            model_name="seancecourslinguamigo",
            name="valide",
            field=models.BooleanField(default=True),
        ),
    ]
