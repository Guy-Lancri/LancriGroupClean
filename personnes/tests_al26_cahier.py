"""AL-26 — journal langues + cahier cours (pages séparées)."""

from datetime import date

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from referentiels.models import Langue, Pays
from societes.models import Societe

from .linguamigo import enregistrer_langues_a_apprendre, ajouter_seance_cours, stats_cahier
from .models import Personne, PersonneJournal, ProfilLinguAmigo, SeanceCoursLinguAmigo

GROUPE_ADMINISTRATEURS_LANCRI = "Administrateurs LancriGroup"


class Al26JournalCahierTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.pays = Pays.objects.create(
            code_iso2="BE", code_iso3="BEL", nom="Belgique", nom_local="België"
        )
        cls.langues = {}
        for code, nom in (("fr", "Français"), ("es", "Espagnol"), ("en", "Anglais")):
            cls.langues[code] = Langue.objects.create(
                code=code, nom=nom, nom_local=nom, actif=True
            )
        cls.branche_la = Societe.objects.create(
            slug="linguamigo", nom="LinguAmigo", actif=True
        )
        cls.personne = Personne.objects.create(
            type_personne="PP",
            nom="Client",
            prenom="AL26",
            ville="Bruxelles",
            email="al26@example.test",
            pays_residence=cls.pays,
            langue_communication=cls.langues["fr"],
            statut="ACTIF",
        )
        groupe, _ = Group.objects.get_or_create(name=GROUPE_ADMINISTRATEURS_LANCRI)
        cls.user = User.objects.create_superuser("guy_al26", "a@test", "x")
        cls.user.groups.add(groupe)

    def test_journal_sur_changement_langues(self):
        enregistrer_langues_a_apprendre(
            self.personne, [self.langues["es"]], auteur=self.user
        )
        self.assertEqual(PersonneJournal.objects.filter(personne=self.personne).count(), 1)
        entree = PersonneJournal.objects.get(personne=self.personne)
        self.assertIn("Espagnol", entree.texte)
        self.assertIsNotNone(entree.cree_le)

        enregistrer_langues_a_apprendre(
            self.personne, [self.langues["es"]], auteur=self.user
        )
        self.assertEqual(PersonneJournal.objects.filter(personne=self.personne).count(), 1)

        enregistrer_langues_a_apprendre(
            self.personne, [self.langues["en"], self.langues["es"]], auteur=self.user
        )
        self.assertEqual(PersonneJournal.objects.filter(personne=self.personne).count(), 2)

    def test_cahier_seance_et_stats(self):
        profil = enregistrer_langues_a_apprendre(self.personne, [self.langues["es"]])
        ajouter_seance_cours(
            profil,
            date_seance=date(2026, 12, 6),
            duree_quarts_heure=2,
            numero=1,
            niveau="A2",
            valide=True,
        )
        ajouter_seance_cours(
            profil,
            date_seance=date(2026, 12, 5),
            duree_quarts_heure=1,
            numero=2,
            niveau="A1",
        )
        seances = list(profil.seances_cours.all())
        self.assertEqual(seances[0].date_seance, date(2026, 12, 6))  # latest first
        self.assertEqual(stats_cahier(seances), (2, 2))
        self.assertEqual(seances[0].duree_label(), "½ h")

    def test_fiche_la_boutons_sans_blocs(self):
        self.client.force_login(self.user)
        enregistrer_langues_a_apprendre(self.personne, [self.langues["es"]])
        r = self.client.get(
            reverse("personne_edit", args=[self.personne.pk]) + "?from=la"
        )
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Journal")
        self.assertContains(r, "Cahier")
        self.assertContains(r, reverse("personne_journal_la", args=[self.personne.pk]))
        self.assertContains(r, reverse("personne_cahier_la", args=[self.personne.pk]))
        self.assertNotContains(r, "cahier-cours-la")
        self.assertNotContains(r, "Ajouter au journal")
        self.assertContains(r, 'id="bloc-identification-admin"')
        self.assertContains(r, "Type de dossier")
        self.assertNotContains(r, "Identification administrative")

    def test_pages_journal_et_cahier(self):
        self.client.force_login(self.user)
        enregistrer_langues_a_apprendre(self.personne, [self.langues["es"]])
        r = self.client.get(reverse("personne_journal_la", args=[self.personne.pk]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Espagnol")

        r2 = self.client.get(reverse("personne_cahier_la", args=[self.personne.pk]))
        self.assertEqual(r2.status_code, 200)
        self.assertContains(r2, "séance")
        self.assertContains(r2, "Niveau")

        r3 = self.client.post(
            reverse("personne_cahier_la", args=[self.personne.pk]),
            {
                "cahier_ajouter": "1",
                "cahier_date": "2026-12-06",
                "cahier_numero": "3",
                "cahier_niveau": "B1",
                "cahier_duree": "4",
                "cahier_valide": "1",
            },
        )
        self.assertEqual(r3.status_code, 302)
        s = SeanceCoursLinguAmigo.objects.get(numero=3)
        self.assertEqual(s.niveau, "B1")
        self.assertTrue(s.valide)
        self.assertEqual(s.duree_quarts_heure, 4)
