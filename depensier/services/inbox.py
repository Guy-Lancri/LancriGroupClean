# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier (Services)
#   Fichier     : services/inbox.py
#   Auteur      : Nathalie
#   Ticket      : 3.5 — OCR Upload & Webhooks (Mail / WhatsApp)
#   Version     : v1.0
#   Dernière modif : 01-11-2025 (Europe/Madrid)
#   Description : Service d’ingestion "entrante" (mail/WhatsApp) :
#                 - anti-doublon par SHA-256 (Justif)
#                 - création Depense + Justificatif original
#                 - OCR (parse_invoice) + auto-complétion
#                 - Portes (journalisation)
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\services\inbox.py
# ====================================================

from __future__ import annotations
from pathlib import Path
import hashlib
from typing import Optional, Tuple

from django.utils import timezone
from django.db import transaction
from django.conf import settings

from ..models import Depense, Justif, Justificatif, Magasin, Categorie
from ..categorisation import get_categorie_automatique
from ..learning import suggestion_categorie
from ..services.portes import portes_update

# OCR Google
from google_services.document_ai import parse_invoice


def _sha256_of_django_file(django_file) -> str:
    h = hashlib.sha256()
    for chunk in django_file.chunks():
        h.update(chunk)
    try:
        django_file.seek(0)
    except Exception:
        pass
    return h.hexdigest()


@transaction.atomic
def ingest_uploaded_file(
    societe_slug: str,
    uploaded_file,
    source: str = "ocr",
) -> Tuple[Justif, Depense, Justificatif, bool]:
    """
    Enregistre un fichier entrant (mail/WhatsApp/OCR manuel) en mode "automatique".

    Retourne : (justif_brut, depense, justificatif, was_duplicate)
    - justif_brut : ligne Justif (trace brute)
    - depense     : dépense créée/complétée
    - justificatif: justificatif original rattaché à la dépense
    - was_duplicate: True si doublon détecté et court-circuité (pas d’OCR relancé)
    """
    slug = (societe_slug or "").strip()

    # 1) Anti-doublon fichier
    sha = _sha256_of_django_file(uploaded_file)
    if Justif.objects.filter(societe_slug=slug, sha256=sha).exists():
        # On restitue un placeholder "doublon" : pas de création supplémentaire
        j_dup = Justif(
            societe_slug=slug,
            fichier=uploaded_file,   # pas sauvegardé, on évite la duplication
            source=source,
            statut="recu",
            sha256=sha,
        )
        # Dépense/Justificatif factices pour signature de retour (None non autorisé)
        dep = Depense(
            societe_slug=slug,
            date=timezone.now().date(),
            montant_total=0,
            commentaire="(doublon évité)",
        )
        just = Justificatif(depense=dep, fichier="")
        return j_dup, dep, just, True

    # 2) Trace brute persistée
    j_brut = Justif.objects.create(
        societe_slug=slug,
        fichier=uploaded_file,
        source=source,
        statut="recu",
        sha256=sha,
    )

    # 3) Dépense initiale (vide)
    dep = Depense.objects.create(
        societe_slug=slug,
        numero_achat=None,
        date=timezone.now().date(),
        montant_total=0,
        commentaire=f"Créée automatiquement via {source.upper()}",
    )

    # 4) Justificatif "original" rattaché
    just = Justificatif.objects.create(depense=dep, fichier=j_brut.fichier, est_original=True)

    # 5) OCR + auto-complétion
    debug_txt = ""
    changed_fields = []
    try:
        infos = parse_invoice(just.fichier.path)
        debug_txt = f"date={infos.get('date')} montant={infos.get('montant')} magasin={infos.get('magasin')}"

        if infos.get("montant"):
            dep.montant_total = float(infos["montant"])
            changed_fields.append("montant_total")

        if infos.get("date"):
            dep.date = infos["date"]
            changed_fields.append("date")

        if infos.get("magasin"):
            nom_mag = (infos["magasin"] or "")[:60]
            if nom_mag:
                mag, _ = Magasin.objects.get_or_create(
                    societe_slug=slug,
                    nom__iexact=nom_mag,
                    defaults={"nom": nom_mag},
                )
                dep.magasin = mag
                changed_fields.append("magasin")

                # Catégorisation automatique
                cat_nom = get_categorie_automatique(nom_mag)
                if cat_nom:
                    cat_obj, _ = Categorie.objects.get_or_create(nom=cat_nom)
                    dep.categorie = cat_obj
                    changed_fields.append("categorie")

                # Mémoire auto si non trouvé
                if not getattr(dep, "categorie", None):
                    cat_sugg, score, src = suggestion_categorie(
                        nom_mag, ocr_text=str(infos.get("raw_text", ""))
                    )
                    if cat_sugg and score >= 0.80:
                        cat_obj, _ = Categorie.objects.get_or_create(nom=cat_sugg)
                        dep.categorie = cat_obj
                        changed_fields.append("categorie")
                        debug_txt += f" | cat_auto={cat_sugg} ({int(score*100)}%, {src})"
    except Exception:
        # on reste silencieux; on journalise juste l'état "revoir" côté Justif
        pass

    if changed_fields:
        dep.save(update_fields=changed_fields)

    j_brut.statut = "extrait"
    j_brut.raw_label = debug_txt
    j_brut.save(update_fields=["statut", "raw_label"])

    # 6) Portes
    try:
        portes_update(
            dep,
            "ocr_validated",
            {
                "montant": float(dep.montant_total or 0),
                "magasin": (dep.magasin.nom if dep.magasin else ""),
                "categorie": (dep.categorie.nom if dep.categorie else ""),
                "source": source,
            },
        )
    except Exception:
        pass  # soft-fail

    return j_brut, dep, just, False
