"""AL-27 — entretien objectifs + conversation + langue Cahier interne."""

from datetime import date

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from referentiels.models import Langue, Pays
from societes.models import Societe

from .linguamigo import (
    ajouter_seance_cours,
    enregistrer_langues_a_apprendre,
    enregistrer_objectifs_langue,
    source_depuis_champs,
)
from .models import ObjectifLangueLinguAmigo, Personne, SeanceCoursLinguAmigo

GROUPE_ADMINISTRATEURS_LANCRI = "Administrateurs LancriGroup"


class Al27EntretienConversationTests(TestCase):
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
        Societe.objects.create(slug="linguamigo", nom="LinguAmigo", actif=True)
        cls.personne = Personne.objects.create(
            type_personne="PP",
            nom="Lancri",
            prenom="Guy",
            ville="Bruxelles",
            email="guy-al27@example.test",
            pays_residence=cls.pays,
            langue_communication=cls.langues["fr"],
            statut="ACTIF",
        )
        groupe, _ = Group.objects.get_or_create(name=GROUPE_ADMINISTRATEURS_LANCRI)
        cls.user = User.objects.create_superuser("guy_al27", "a@test", "x")
        cls.user.groups.add(groupe)

    def test_objectifs_par_langue_ecriture_directe(self):
        profil = enregistrer_langues_a_apprendre(self.personne, [self.langues["es"]])
        obj = enregistrer_objectifs_langue(
            profil,
            self.langues["es"],
            but="Vacances",
            besoin_concret="Faire ses courses",
            centres_interet="Aller au marché",
            source="oral",
        )
        self.assertEqual(obj.but, "Vacances")
        self.assertEqual(obj.source, "oral")
        self.assertEqual(
            ObjectifLangueLinguAmigo.objects.filter(profil=profil).count(), 1
        )
        # Upsert same langue
        enregistrer_objectifs_langue(
            profil,
            self.langues["es"],
            but="Voyages",
            besoin_concret="Courses",
            centres_interet="Marché",
            source="saisie",
        )
        self.assertEqual(
            ObjectifLangueLinguAmigo.objects.filter(profil=profil).count(), 1
        )
        self.assertEqual(
            ObjectifLangueLinguAmigo.objects.get(profil=profil).but, "Voyages"
        )

    def test_cahier_langue_interne(self):
        profil = enregistrer_langues_a_apprendre(self.personne, [self.langues["es"]])
        s = ajouter_seance_cours(
            profil,
            date_seance=date(2026, 12, 6),
            langue=self.langues["es"],
            niveau="A1",
            numero=1,
        )
        self.assertEqual(s.langue_id, self.langues["es"].pk)

        self.client.force_login(self.user)
        r = self.client.post(
            reverse("personne_cahier_la", args=[self.personne.pk]),
            {
                "cahier_ajouter": "1",
                "cahier_date": "2026-12-07",
                "cahier_numero": "2",
                "cahier_niveau": "A2",
                "cahier_duree": "2",
                "cahier_valide": "1",
                "cahier_langue": str(self.langues["es"].pk),
            },
        )
        self.assertEqual(r.status_code, 302)
        s2 = SeanceCoursLinguAmigo.objects.get(numero=2)
        self.assertEqual(s2.langue_id, self.langues["es"].pk)

        page = self.client.get(reverse("personne_cahier_la", args=[self.personne.pk]))
        self.assertContains(page, "Langue (interne)")
        self.assertContains(page, "Espagnol")

    def test_source_depuis_champs_mixte(self):
        self.assertEqual(source_depuis_champs(["oral", "oral", "oral"]), "oral")
        self.assertEqual(source_depuis_champs(["saisie", "saisie"]), "saisie")
        self.assertEqual(source_depuis_champs(["oral", "saisie", "oral"]), "mixte")

    def test_conversation_post_fr_es(self):
        enregistrer_langues_a_apprendre(self.personne, [self.langues["es"]])
        self.client.force_login(self.user)
        url = reverse("personne_conversation_la", args=[self.personne.pk])
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Démarrer la conversation")
        self.assertContains(r, "à l’oral")
        self.assertContains(r, "Répondre au micro")
        self.assertContains(r, "Français")

        r2 = self.client.post(
            url,
            {
                "langue_cible": str(self.langues["es"].pk),
                "but": "Vacances",
                "besoin_concret": "Faire ses courses",
                "centres_interet": "Aller au marché",
                "mode_but": "oral",
                "mode_besoin_concret": "saisie",
                "mode_centres_interet": "oral",
            },
        )
        self.assertEqual(r2.status_code, 302)
        self.assertEqual(
            r2.url, reverse("personne_entretien_la", args=[self.personne.pk])
        )
        obj = ObjectifLangueLinguAmigo.objects.get(
            profil__personne=self.personne, langue=self.langues["es"]
        )
        self.assertEqual(obj.but, "Vacances")
        self.assertEqual(obj.besoin_concret, "Faire ses courses")
        self.assertEqual(obj.centres_interet, "Aller au marché")
        self.assertEqual(obj.source, "mixte")

        r3 = self.client.get(reverse("personne_entretien_la", args=[self.personne.pk]))
        self.assertContains(r3, "Vacances")
        self.assertContains(r3, "Espagnol")
        self.assertContains(r3, "Mixte")

    def test_bandeau_fiche_demarrer(self):
        self.client.force_login(self.user)
        r = self.client.get(
            reverse("personne_edit", args=[self.personne.pk]) + "?from=la"
        )
        self.assertContains(r, "Démarrer la conversation")
        self.assertContains(r, reverse("personne_conversation_la", args=[self.personne.pk]))
        self.assertContains(r, "Entretien")

    def test_accueil_la_demarrer_sans_personne(self):
        self.client.force_login(self.user)
        r = self.client.get(reverse("dashboard:linguamigo_placeholder"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Sans fiche ouverte")
        self.assertContains(r, "disabled")

    def test_accueil_la_demarrer_avec_personne(self):
        self.client.force_login(self.user)
        r = self.client.get(
            reverse("dashboard:linguamigo_placeholder")
            + f"?personne={self.personne.pk}"
        )
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, self.personne.prenom)
        self.assertContains(
            r, reverse("personne_conversation_la", args=[self.personne.pk])
        )
        self.assertNotContains(r, "Sans fiche ouverte")
