from django.utils import timezone

from compteurs.models import Compteur


def obtenir_prochaine_reference(categorie):
    """
    V1 : utilise le compteur actuel.
    V2 : sera remplacé par le Service de Numérotation.
    """
    return Compteur.prochain_numero(categorie)


def synchroniser_branches(personne, societes):
    """
    Aligne les rattachements PersonneSociete (Branches) sur la sélection fiche.
    Conservateur : désélection → INACTIF (pas de suppression), pour garder
    l'historique et les futurs AccesUtilisateur / modules (ex. LA).
    """
    from .models import PersonneSociete

    selection_ids = {s.pk for s in societes}
    aujourd_hui = timezone.localdate()

    for lien in personne.rattachements_branches.filter(statut_relation="ACTIF"):
        if lien.societe_id not in selection_ids:
            lien.statut_relation = "INACTIF"
            lien.date_fin = aujourd_hui
            lien.save(update_fields=["statut_relation", "date_fin"])

    for societe in societes:
        lien = personne.rattachements_branches.filter(societe=societe).first()
        if lien is None:
            PersonneSociete.objects.create(
                personne=personne,
                societe=societe,
                fonction="",
                statut_relation="ACTIF",
                date_debut=aujourd_hui,
            )
            continue
        if lien.statut_relation != "ACTIF":
            lien.statut_relation = "ACTIF"
            lien.date_fin = None
            if lien.date_debut is None:
                lien.date_debut = aujourd_hui
            lien.save(
                update_fields=["statut_relation", "date_fin", "date_debut"]
            )


def branches_actives(personne):
    """Branches (Societe) actives pour une personne — point d'entrée stable."""
    return [
        lien.societe
        for lien in personne.rattachements_branches.filter(
            statut_relation="ACTIF"
        ).select_related("societe")
    ]
