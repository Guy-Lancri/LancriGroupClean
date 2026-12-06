# Port local du correctif LG-audit PR #3 (0021).
# Dépend de 0019 ici : LancriGroup n'a pas encore personnejournal (0020 audit).

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('personnes', '0019_alter_personne_civilite'),
        ('societes', '0003_rattachement_branches_personne'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='personnesociete',
            options={'verbose_name': 'Rattachement Branche', 'verbose_name_plural': 'Rattachements Branches'},
        ),
        migrations.AlterField(
            model_name='accesutilisateur',
            name='personne_societe',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='acces_utilisateurs', to='personnes.personnesociete'),
        ),
        migrations.AlterField(
            model_name='personnesociete',
            name='date_debut',
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name='personnesociete',
            name='fonction',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
        migrations.AlterField(
            model_name='personnesociete',
            name='personne',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='rattachements_branches', to='personnes.personne'),
        ),
        migrations.AlterField(
            model_name='personnesociete',
            name='societe',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='rattachements_personnes', to='societes.societe'),
        ),
        migrations.AddConstraint(
            model_name='personnesociete',
            constraint=models.UniqueConstraint(fields=('personne', 'societe'), name='uniq_personne_branche'),
        ),
    ]
