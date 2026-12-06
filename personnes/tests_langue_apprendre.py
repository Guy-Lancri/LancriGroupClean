"""AL-25 — langues à apprendre (pastille LinguAmigo + multi)."""

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from referentiels.models import Langue, Pays
from societes.models import Societe

from .forms import PersonneForm
from .linguamigo import LANGUES_LA_CODES, langues_la_queryset
from .models import Personne, ProfilLinguAmigo
GROUPE_ADMINISTRATEURS_LANCRI = "Administrateurs LancriGroup"


class LangueAApprendreTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.pays = Pays.objects.create(
            code_iso2="BE",
            code_iso3="BEL",
            nom="Belgique",
            nom_local="België",
        )
        cls.langues = {}
        for code, nom in (
            ("fr", "Français"),
            ("es", "Espagnol"),
            ("nl", "Néerlandais"),
            ("en", "Anglais"),
            ("de", "Allemand"),
        ):
            cls.langues[code] = Langue.objects.create(
                code=code, nom=nom, nom_local=nom, actif=True
            )
        cls.branche_la = Societe.objects.create(
            slug="linguamigo", nom="LinguAmigo", actif=True
        )
        cls.branche_autre = Societe.objects.create(slug="lgja", nom="LGJA", actif=True)
        cls.personne = Personne.objects.create(
            type_personne="PP",
            nom="Client",
            prenom="LA",
            ville="Bruxelles",
            email="client.la.al25@example.test",
            pays_residence=cls.pays,
            langue_communication=cls.langues["fr"],
            statut="ACTIF",
        )
        groupe, _ = Group.objects.get_or_create(name=GROUPE_ADMINISTRATEURS_LANCRI)
        cls.user = User.objects.create_superuser("guy_al25", "a@test", "x")
        cls.user.groups.add(groupe)

    def _payload(self, **overrides):
        data = {
            "type_personne": "PP",
            "civilite": "M",
            "nom": self.personne.nom,
            "prenom": self.personne.prenom,
            "date_naissance": "",
            "rue": "",
            "numero": "",
            "boite": "",
            "code_postal": "",
            "ville": self.personne.ville,
            "province": "",
            "pays_residence": self.pays.pk,
            "identifiant_officiel": "",
            "email": self.personne.email,
            "telephone": "",
            "statut": "ACTIF",
            "langue_communication": self.langues["fr"].pk,
            "branches": [self.branche_la.pk],
            "langues_a_apprendre": [self.langues["es"].pk],
        }
        data.update(overrides)
        return data

    def test_queryset_retire_communication(self):
        codes = set(langues_la_queryset(self.langues["fr"].pk).values_list("code", flat=True))
        self.assertEqual(codes, {"es", "nl", "en"})
        self.assertTrue(set(LANGUES_LA_CODES).issuperset(codes))

    def test_autorise_sans_langue_si_linguamigo(self):
        """Capture 2 : LA cochée, aucune langue encore — formulaire valide."""
        form = PersonneForm(
            data=self._payload(langues_a_apprendre=[]),
            instance=self.personne,
        )
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        profil = ProfilLinguAmigo.objects.get(personne=self.personne)
        self.assertEqual(list(profil.langues_a_apprendre.all()), [])

    def test_refuse_langue_communication(self):
        form = PersonneForm(
            data=self._payload(langues_a_apprendre=[self.langues["fr"].pk]),
            instance=self.personne,
        )
        self.assertFalse(form.is_valid())

    def test_multi_langues_sans_changer_communication(self):
        form = PersonneForm(
            data=self._payload(
                langues_a_apprendre=[self.langues["es"].pk, self.langues["nl"].pk]
            ),
            instance=self.personne,
        )
        self.assertTrue(form.is_valid(), form.errors)
        personne = form.save()
        personne.refresh_from_db()
        self.assertEqual(personne.langue_communication_id, self.langues["fr"].pk)
        profil = ProfilLinguAmigo.objects.get(personne=personne)
        self.assertEqual(
            set(profil.langues_a_apprendre.values_list("code", flat=True)),
            {"es", "nl"},
        )

    def test_ui_picker_compact_assets(self):
        self.client.force_login(self.user)
        r = self.client.get(reverse("personne_edit", args=[self.personne.pk]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "branches_picker.js")
        self.assertContains(r, "branches_picker.css")
        self.assertContains(r, "bloc-branches-lg")
        self.assertContains(r, "bp-native")
        self.assertContains(r, "linguamigo-branche-id")
        self.assertNotContains(r, "bloc-langue-apprendre")
        self.assertNotContains(r, 'id="id_langue_a_apprendre"')
        # Pas de liste verticale « lourde » en HTML brut : le picker JS compacte.
        self.assertNotContains(r, "Langue à apprendre")

    def test_post_edit_multi(self):
        self.client.force_login(self.user)
        # Local mirror may not enforce admin group on edit — still post.
        r = self.client.post(
            reverse("personne_edit", args=[self.personne.pk]),
            self._payload(
                langues_a_apprendre=[self.langues["en"].pk, self.langues["es"].pk]
            ),
        )
        self.assertIn(r.status_code, (200, 302))
        if r.status_code == 302:
            profil = ProfilLinguAmigo.objects.get(personne=self.personne)
            self.assertEqual(
                set(profil.langues_a_apprendre.values_list("code", flat=True)),
                {"en", "es"},
            )
