# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : depensier_seed_test.py
#   Auteur      : Nathalie (dev) – pour Guy
#   Ticket      : 3.4.3_V3-B — Données de test (seed enrichi)
#   Version     : v1.6
#   Créé le     : 21-10-2025 (Europe/Madrid)
#   Description : Seed riche (catégories, magasins, dates 18 mois, HT/TVA/TTC si présents)
#                 + justificatifs NUMÉROTÉS séquentiels (J00001, J00002, ...)
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\management\commands\depensier_seed_test.py
# ====================================================

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify
from django.db import IntegrityError
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
import random, string, secrets

from depensier.models import Depense, Magasin
try:
    from depensier.models import Categorie as CategoryModel
except ImportError:
    from depensier.models import Category as CategoryModel  # secours

TEST_PREFIX = "[TEST] "

def D(x):  # Decimal helper
    return (x if isinstance(x, Decimal) else Decimal(str(x))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def field_exists(Model, name: str) -> bool:
    return name in [f.name for f in Model._meta.get_fields()]

def first_existing_field(Model, candidates):
    for c in candidates:
        if field_exists(Model, c):
            return c
    return None

def rand_suffix(n=4):
    alphabet = string.ascii_lowercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(n))

def create_or_get_with_unique_slug(Model, name_value, name_field, slug_field=None, mark_test_flag=True):
    try:
        obj = Model.objects.get(**{f"{name_field}__iexact": name_value})
        if field_exists(Model, "is_test") and mark_test_flag and not getattr(obj, "is_test", False):
            setattr(obj, "is_test", True); obj.save()
        return obj, False
    except Model.DoesNotExist:
        pass

    obj = Model()
    setattr(obj, name_field, f"{TEST_PREFIX}{name_value}" if mark_test_flag else name_value)

    if slug_field and field_exists(Model, slug_field):
        base = slugify(getattr(obj, name_field)) or slugify(name_value) or "item"
        slug_val = base
        while True:
            setattr(obj, slug_field, slug_val)
            try:
                if field_exists(Model, "is_test") and mark_test_flag:
                    setattr(obj, "is_test", True)
                obj.save()
                break
            except IntegrityError:
                slug_val = f"{base}-{rand_suffix()}"
    else:
        if field_exists(Model, "is_test") and mark_test_flag:
            setattr(obj, "is_test", True)
        obj.save()

    return obj, True

class Command(BaseCommand):
    help = "Crée des données de test riches (DEBUG uniquement) : catégories, magasins, dépenses variées 18 mois + justificatifs numérotés."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Cette commande ne peut s’exécuter qu’en DEBUG.")

        # === Champs variables selon tes modèles ===
        cat_name_field  = first_existing_field(CategoryModel, ("name","nom","libelle","label","titre","title")) or "name"
        cat_slug_field  = "slug" if field_exists(CategoryModel, "slug") else None

        shop_name_field = first_existing_field(Magasin, ("nom","name","libelle","label","titre","title")) or "nom"
        shop_slug_field = "slug" if field_exists(Magasin, "slug") else None

        dep_cat_fk   = first_existing_field(Depense, ("categorie","category","categorie_fk","category_fk"))
        dep_shop_fk  = first_existing_field(Depense, ("magasin_fk","magasin","shop","store"))
        dep_date     = first_existing_field(Depense, ("date","date_achat","created_at")) or "date"
        dep_ttc      = first_existing_field(Depense, ("montant_total","ttc","total","amount","price","valeur"))
        dep_ht       = first_existing_field(Depense, ("montant_ht","ht","base_ht","hors_taxe"))
        dep_tva_amt  = first_existing_field(Depense, ("tva","tax","vat","montant_tva","tva_montant"))
        dep_tva_rate = first_existing_field(Depense, ("tva_rate","taux_tva","vat_rate","tax_rate"))
        dep_comment  = first_existing_field(Depense, ("commentaire","comment","note","remarks","description"))
        dep_justif   = first_existing_field(Depense, ("justificatif_url","justificatif","piece_jointe_url"))
        dep_jnum     = first_existing_field(Depense, ("justif_num","numero_justificatif","justificatif_numero"))

        # === Catégories & Magasins cibles ===
        categories_target = ["Matériel","Outillage","Jardinage","Plomberie","Épicerie","Légumes","Repas","Essence"]
        shops_target = ["Bricofonsa","Hiperber","Leroy Merlin","Mercadona","Ferretería Central","Repsol"]

        cats = []
        for name in categories_target:
            c, _ = create_or_get_with_unique_slug(CategoryModel, name, name_field=cat_name_field, slug_field=cat_slug_field, mark_test_flag=True)
            cats.append(c)

        shops = []
        for nom in shops_target:
            m, _ = create_or_get_with_unique_slug(Magasin, nom, name_field=shop_name_field, slug_field=shop_slug_field, mark_test_flag=True)
            shops.append(m)

        # === Scénarios réalistes ===
        scenarios = [
            ("Plomberie","Bricofonsa","Raccord laiton 32 + Té mixte + réduc. 1''→3/4", D("12"), D("28"), 21),
            ("Jardinage","Leroy Merlin","Tuyau PE 25x16 + accessoires arrosage",      D("10"), D("24"), 21),
            ("Épicerie","Hiperber","Pain, chocolat, fromage, café",                    D("8"),  D("45"), 10),
            ("Légumes","Mercadona","Tomates, pommes de terre, oignons",                D("5"),  D("20"), 4),
            ("Outillage","Ferretería Central","Embouts, clés, tournevis",              D("9"),  D("35"), 21),
            ("Matériel","Bricofonsa","Chevilles + visserie + colliers",               D("6"),  D("18"), 21),
            ("Repas","Hiperber","Déjeuner rapide / sandwichs",                         D("6"),  D("16"), 10),
            ("Essence","Repsol","Carburant véhicule / bidon tondeuse",                 D("15"), D("90"), 21),
        ]

        def find_by_name(objs, field, target):
            t = target.lower()
            for o in objs:
                if getattr(o, field).lower().endswith(t):
                    return o
            return random.choice(objs)

        def pick_cat(name):  return find_by_name(cats,  cat_name_field,  name)
        def pick_shop(name): return find_by_name(shops, shop_name_field, name)

        # === Génération : 80 dépenses sur 18 mois + justificatif numéroté ===
        created = 0
        today = timezone.now().date()
        next_num = 1  # numérotation interne croissante des justificatifs

        for _ in range(80):
            cat_name, shop_name, label, ttc_min, ttc_max, taux = random.choice(scenarios)
            cat_obj  = pick_cat(cat_name)
            shop_obj = pick_shop(shop_name)

            d_date = today - timedelta(days=random.randint(0, 540))  # ~18 mois
            ttc_value = D(random.uniform(float(ttc_min), float(ttc_max)))
            rate_val = Decimal(str(taux))

            # Préparation des montants HT/TVA si les champs existent
            ht_value = tva_value = None
            if dep_ht and dep_tva_amt:
                ht_value = (ttc_value / (Decimal("1.00") + rate_val/Decimal("100"))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                tva_value = (ttc_value - ht_value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

            # Création
            dep = Depense()
            setattr(dep, dep_date, d_date)

            # Montant TTC obligatoire
            if dep_ttc:
                setattr(dep, dep_ttc, ttc_value)

            # Catégorie & Magasin obligatoires (si champs dispo)
            if dep_cat_fk:
                setattr(dep, dep_cat_fk, cat_obj)
            if dep_shop_fk:
                setattr(dep, dep_shop_fk, shop_obj)

            # Commentaire lisible + J-numéro intégré (utile pour tests de recherche)
            if dep_comment:
                setattr(dep, dep_comment, f"{TEST_PREFIX}{label} — {cat_name} @ {shop_name} — J{next_num:05d}")

            # Justificatif : numéro interne + URL factice
            if dep_jnum:
                setattr(dep, dep_jnum, next_num)
            if dep_justif:
                setattr(dep, dep_justif, f"https://example.com/justif/J{next_num:05d}.pdf")

            # Taux / HT / TVA (si présents)
            if dep_tva_rate:
                setattr(dep, dep_tva_rate, rate_val)
            if dep_ht and ht_value is not None:
                setattr(dep, dep_ht, ht_value)
            if dep_tva_amt and tva_value is not None:
                setattr(dep, dep_tva_amt, tva_value)

            # Flag test
            if field_exists(Depense, "is_test"):
                setattr(dep, "is_test", True)

            dep.save()
            created += 1
            next_num += 1

        self.stdout.write(self.style.SUCCESS(
            f"Seed TEST enrichi : {len(cats)} catégories, {len(shops)} magasins, {created} dépenses (18 mois, TTC+cat+mag+justif numérotés)."
        ))
