from django.test import TestCase

from referentiels.models import Langue, Pays
from societes.models import Societe

from .forms import PersonneForm
from .models import Personne, PersonneSociete
from .services import branches_actives, synchroniser_branches


class BranchesRattachementTests(TestCase):
    def setUp(self):
        self.pays = Pays.objects.create(
            code_iso2="BE",
            code_iso3="BEL",
            nom="Belgique",
            nom_local="België",
        )
        self.langue = Langue.objects.create(
            code="fr",
            nom="Français",
            nom_local="Français",
        )
        self.branche_a = Societe.objects.create(slug="lgja", nom="LGJA")
        self.branche_b = Societe.objects.create(slug="depensier", nom="Dépensier")
        self.personne = Personne.objects.create(
            type_personne="PP",
            nom="Dupont",
            prenom="Jean",
            ville="Bruxelles",
            email="jean.dupont@example.com",
            pays_residence=self.pays,
            langue_communication=self.langue,
            statut="ACTIF",
        )

    def test_synchroniser_cree_et_desactive_sans_supprimer(self):
        synchroniser_branches(self.personne, [self.branche_a, self.branche_b])
        self.assertEqual(
            set(branches_actives(self.personne)),
            {self.branche_a, self.branche_b},
        )

        synchroniser_branches(self.personne, [self.branche_a])
        self.assertEqual(branches_actives(self.personne), [self.branche_a])

        inactif = PersonneSociete.objects.get(
            personne=self.personne,
            societe=self.branche_b,
        )
        self.assertEqual(inactif.statut_relation, "INACTIF")
        self.assertIsNotNone(inactif.date_fin)

        synchroniser_branches(self.personne, [self.branche_a, self.branche_b])
        self.assertEqual(
            set(branches_actives(self.personne)),
            {self.branche_a, self.branche_b},
        )
        self.assertEqual(
            PersonneSociete.objects.filter(personne=self.personne).count(),
            2,
        )

    def test_formulaire_enregistre_branches(self):
        form = PersonneForm(
            data={
                "type_personne": "PP",
                "civilite": "M",
                "nom": "Martin",
                "prenom": "Alice",
                "date_naissance": "",
                "rue": "",
                "numero": "",
                "boite": "",
                "code_postal": "",
                "ville": "Liège",
                "province": "",
                "pays_residence": self.pays.pk,
                "identifiant_officiel": "",
                "email": "alice.martin@example.com",
                "telephone": "",
                "statut": "EN_COURS",
                "langue_communication": self.langue.pk,
                "branches": [self.branche_a.pk],
            }
        )
        self.assertTrue(form.is_valid(), form.errors)
        personne = form.save()
        self.assertEqual(branches_actives(personne), [self.branche_a])
