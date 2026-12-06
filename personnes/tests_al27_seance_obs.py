"""AL-27 étape 2 — démarrer séance + observations point 2 Cahier."""

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from referentiels.models import Langue, Pays
from societes.models import Societe

from .linguamigo import enregistrer_langues_a_apprendre, enregistrer_objectifs_langue
from .models import Personne, SeanceCoursLinguAmigo

GROUPE_ADMINISTRATEURS_LANCRI = "Administrateurs LancriGroup"


class Al27SeanceObservationsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.pays = Pays.objects.create(
            code_iso2="BE", code_iso3="BEL", nom="Belgique", nom_local="België"
        )
        cls.langues = {}
        for code, nom in (("fr", "Français"), ("es", "Espagnol")):
            cls.langues[code] = Langue.objects.create(
                code=code, nom=nom, nom_local=nom, actif=True
            )
        Societe.objects.create(slug="linguamigo", nom="LinguAmigo", actif=True)
        cls.personne = Personne.objects.create(
            type_personne="PP",
            nom="Lancri",
            prenom="Guy",
            ville="Bruxelles",
            email="guy-seance@example.test",
            pays_residence=cls.pays,
            langue_communication=cls.langues["fr"],
            statut="ACTIF",
        )
        groupe, _ = Group.objects.get_or_create(name=GROUPE_ADMINISTRATEURS_LANCRI)
        cls.user = User.objects.create_superuser("guy_seance", "a@test", "x")
        cls.user.groups.add(groupe)
        cls.profil = enregistrer_langues_a_apprendre(
            cls.personne, [cls.langues["es"]], auteur=cls.user
        )
        enregistrer_objectifs_langue(
            cls.profil,
            cls.langues["es"],
            but="Vacances",
            besoin_concret="Courses",
            centres_interet="Marché",
            source="saisie",
        )

    def test_demarrer_seance_puis_observations(self):
        self.client.force_login(self.user)
        r = self.client.get(
            reverse("personne_seance_demarrer_la", args=[self.personne.pk])
        )
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Espagnol")
        self.assertContains(r, "Vacances")

        r2 = self.client.post(
            reverse("personne_seance_demarrer_la", args=[self.personne.pk]),
            {
                "langue_cible": str(self.langues["es"].pk),
                "date_seance": "2026-12-06",
                "duree": "4",
                "niveau": "A2",
                "numero": "1",
            },
        )
        self.assertEqual(r2.status_code, 302)
        seance = SeanceCoursLinguAmigo.objects.get(profil=self.profil, numero=1)
        self.assertEqual(seance.langue_id, self.langues["es"].pk)
        self.assertIn(
            reverse("personne_seance_obs_la", args=[self.personne.pk, seance.pk]),
            r2.url,
        )

        r3 = self.client.post(
            reverse("personne_seance_obs_la", args=[self.personne.pk, seance.pk]),
            {
                "obs_comprehension": "Comprend les consignes simples",
                "obs_production": "Hésite sur le présent",
                "obs_prononciation": "R roulé à renforcer",
                "obs_temps": "Rythme OK",
                "obs_aides": "Répétition lente",
                "obs_rappel": "Revoir courses au marché",
                "mode_obs_comprehension": "oral",
                "mode_obs_production": "saisie",
                "mode_obs_prononciation": "saisie",
                "mode_obs_temps": "saisie",
                "mode_obs_aides": "saisie",
                "mode_obs_rappel": "saisie",
            },
        )
        self.assertEqual(r3.status_code, 302)
        seance.refresh_from_db()
        self.assertTrue(seance.a_observations())
        self.assertEqual(seance.obs_source, "mixte")
        self.assertIn("marché", seance.obs_rappel)
        self.assertIsNotNone(seance.obs_capture_le)

        cahier = self.client.get(reverse("personne_cahier_la", args=[self.personne.pk]))
        self.assertContains(cahier, "Voir / modifier")
        self.assertContains(cahier, "Espagnol")

    def test_bandeau_et_accueil_seance(self):
        self.client.force_login(self.user)
        fiche = self.client.get(
            reverse("personne_edit", args=[self.personne.pk]) + "?from=la"
        )
        self.assertContains(fiche, "Démarrer une séance")
        self.assertContains(
            fiche, reverse("personne_seance_demarrer_la", args=[self.personne.pk])
        )

        accueil = self.client.get(
            reverse("dashboard:linguamigo_placeholder")
            + f"?personne={self.personne.pk}"
        )
        self.assertContains(accueil, "Démarrer une séance")
