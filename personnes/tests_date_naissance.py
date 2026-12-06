"""Formats européens pour date_naissance (PersonneForm)."""

from datetime import date

from django.test import TestCase

from referentiels.models import Langue, Pays

from .forms import PersonneForm


class DateNaissanceFormatsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.pays = Pays.objects.create(
            code_iso2="BE", code_iso3="BEL", nom="Belgique", nom_local="België"
        )
        cls.lang = Langue.objects.create(
            code="fr", nom="Français", nom_local="Français", actif=True
        )

    def _base(self, **extra):
        data = {
            "type_personne": "PP",
            "nom": "Test",
            "ville": "Bruxelles",
            "email": "date.naissance@example.test",
            "statut": "EN_COURS",
            "pays_residence": self.pays.pk,
            "langue_communication": self.lang.pk,
        }
        data.update(extra)
        return data

    def test_accepte_jj_mm_aaaa_tirets(self):
        form = PersonneForm(self._base(date_naissance="14-01-1958"))
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["date_naissance"], date(1958, 1, 14))

    def test_accepte_jj_mm_aaaa_slash(self):
        form = PersonneForm(
            self._base(email="date2@example.test", date_naissance="14/01/1958")
        )
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["date_naissance"], date(1958, 1, 14))

    def test_message_erreur_francais(self):
        form = PersonneForm(self._base(date_naissance="not-a-date"))
        self.assertFalse(form.is_valid())
        self.assertIn(
            "Entrez une date valide (jj-mm-aaaa ou jj/mm/aaaa).",
            form.errors["date_naissance"],
        )
