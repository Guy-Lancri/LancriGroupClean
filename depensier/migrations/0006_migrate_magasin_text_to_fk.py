# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : 0006_migrate_magasin_text_to_fk.py
#   Auteur      : Guy
#   Ticket      : 3.4.4.A.1 / Migration Magasin texte → FK
#   Dernière modif : 01-10-2025 10H25 (Europe/Paris)
#   Description : Convertit Depense.magasin (texte) en Depense.magasin_fk (Magasin)
#                 + crée Magasin (par société) et AliasMagasin si variantes détectées.
# ====================================================

from django.db import migrations


def forwards(apps, schema_editor):
    Depense = apps.get_model("depensier", "Depense")
    Magasin = apps.get_model("depensier", "Magasin")
    AliasMagasin = apps.get_model("depensier", "AliasMagasin")
    DepenseCategory = apps.get_model("depensier", "DepenseCategory")

    # Cache { (societe_id, nom_normalise) -> Magasin.id }
    cache = {}

    # Normalisation simple (sans altérer l’orthographe de référence)
    def norm(s: str) -> str:
        return " ".join(s.strip().split()).lower()

    # Parcours des dépenses existantes
    qs = Depense.objects.select_related("category", "category__societe")
    for dep in qs.iterator():
        raw = (dep.magasin or "").strip()
        if not raw:
            continue

        # Récupère la société via la catégorie
        cat = dep.category  # type: ignore
        if not cat:
            continue
        soc_id = cat.societe_id

        key = (soc_id, norm(raw))
        magasin_obj = None

        # Cache hit
        magasin_id = cache.get(key)
        if magasin_id:
            magasin_obj = Magasin.objects.get(pk=magasin_id)
        else:
            # Cherche un Magasin exact (sensible à la casse) pour la société
            magasin_obj = Magasin.objects.filter(societe_id=soc_id, nom=raw).first()
            if not magasin_obj:
                # Tente une correspondance insensible à la casse
                for m in Magasin.objects.filter(societe_id=soc_id).only("id", "nom"):
                    if norm(m.nom) == key[1]:
                        magasin_obj = m
                        break

            # Crée si absent
            if not magasin_obj:
                magasin_obj = Magasin.objects.create(societe_id=soc_id, nom=raw)

            # Mettez en cache
            cache[key] = magasin_obj.id

        # Crée un alias si le libellé exact diffère du nom de référence
        if raw != magasin_obj.nom:
            AliasMagasin.objects.get_or_create(maitre=magasin_obj, alias=raw)

        # Lie la dépense
        dep.magasin_fk = magasin_obj
        dep.save(update_fields=["magasin_fk"])


def backwards(apps, schema_editor):
    Depense = apps.get_model("depensier", "Depense")
    # En rollback : on remet le champ texte depuis la FK si texte vide
    qs = Depense.objects.select_related("magasin_fk")
    for dep in qs.iterator():
        if getattr(dep, "magasin_fk_id", None) and not (dep.magasin or "").strip():
            dep.magasin = dep.magasin_fk.nom  # type: ignore
            dep.save(update_fields=["magasin"])


class Migration(migrations.Migration):

    dependencies = [
        ("depensier", "0005_magasin_depense_magasin_fk_aliasmagasin"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
