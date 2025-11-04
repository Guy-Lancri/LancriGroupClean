# ====================================================
#  Projet   : LancriGroup
#  Module   : Depensier
#  Fichier  : views.py
#  Auteur   : Guy (MAJ Nathalie)
#  Ticket   : 3.4.5 — tests (C2 — Webhook token, C4 — Confirmation WhatsApp + Excel, D1 — sous-slugs)
#             + D3 — Lignes OCR + D4 — Apprentissage auto
#             + 3.5 / OCR – Upload (Google Document AI)
#  Version  : v6.8
#  Dernière modif : 03-11-2025 🕓 07h50 (Europe/Madrid)
#  Description : Dépensier — filtre mois courant + total_mois, OCR + lignes + mémoire,
#                webhooks Mail/WhatsApp sécurisés, liaison Excel (tests), Portes (sous_slug)
#                + Tri URL (?sort=date|montant|magasin|categorie|numero & dir=asc|desc)
#  Chemin   : C:\Users\Guy\LancriGroup\depensier\views.py
# ====================================================

from pathlib import Path
import hashlib

from django.conf import settings
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST, require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction, models
from django.template.loader import render_to_string
from django.db.models.functions import Cast
from django.db.models import IntegerField
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.urls import reverse
from datetime import datetime
from google_services.document_ai import parse_invoice  # OCR Google
from google_services.pdf_overlay import overlay_text_watermark

from .learning import suggestion_categorie, enregistrer_feedback  # V6 mémoire auto + feedback
from .categorisation import get_categorie_automatique
from .services.portes import portes_update  # A3 (Portes)
from .services.inbox import ingest_uploaded_file

from .models import Depense, Justificatif, Magasin, Justif, Categorie, DepenseLigne
from .forms import DepenseInlineForm, JustificatifForm
def _parse_date_eu(value):
    """Retourne une date en JJ/MM/AAAA si possible (sinon None)."""
    if not value:
        return None
    txt = str(value).strip()
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(txt, fmt).date()
        except ValueError:
            pass
    return None


# ====================================================
#  C4 — LIAISON EXCEL (annuaire test) + ENVOI CONFIRMATION
# ====================================================

# Chemin Excel (tests) — surcharge possible via settings.TEST_DEPENSIERS_XLSX
TEST_DEPENSIERS_XLSX = getattr(
    settings,
    "TEST_DEPENSIERS_XLSX",
    r"C:\Users\Guy\LancriGroup\_tests\db\depensiers_tests.xlsx",
)

def _get_contact_from_excel(slug: str):
    """
    Lit le fichier Excel de test et renvoie un dict pour le slug (gsm_e164, mail).
    Silencieux si fichier manquant/inaccessible.
    """
    try:
        import openpyxl  # lecture simple
        p = Path(TEST_DEPENSIERS_XLSX)
        if not p.exists():
            return None
        wb = openpyxl.load_workbook(str(p), data_only=True, read_only=True)
        sh = wb[wb.sheetnames[0]]
        headers = {}
        for j, cell in enumerate(next(sh.iter_rows(min_row=1, max_row=1))):
            if cell.value is None:
                continue
            headers[str(cell.value).strip().lower()] = j

        def col(name, default=None):
            idx = headers.get(name)
            return idx if idx is not None else default

        col_slug = col("slug")
        col_gsm = col("gsm_e164")
        col_mail = col("mail")
        if col_slug is None:
            return None

        for row in sh.iter_rows(min_row=2):
            val_slug = (str(row[col_slug].value or "").strip().lower())
            if val_slug == (slug or "").strip().lower():
                gsm = str(row[col_gsm].value or "").strip() if col_gsm is not None else ""
                mail = str(row[col_mail].value or "").strip() if col_mail is not None else ""
                return {"slug": val_slug, "gsm_e164": gsm, "mail": mail}
    except Exception:
        return None
    return None

def _send_whatsapp(to_number: str, text: str):
    """
    Point unique d'envoi WhatsApp (stub test).
    Ici, on trace seulement; l’intégration provider sera branchée plus tard.
    Silencieux si indisponible.
    """
    try:
        _ = (to_number, text)
        return True
    except Exception:
        return False


# ========== HOME ==========
def depensier_home(request, societe_slug=None):
    """Page principale : home_liste.html (liste des dépenses)."""
    slug = (societe_slug or "").strip()
    now = timezone.now()

    # 🔹 Récupère mois/année depuis l’URL (?m=...&y=...)
    mois = request.GET.get("m")
    annee = request.GET.get("y")

    try:
        mois = int(mois) if mois else now.month
        annee = int(annee) if annee else now.year
    except ValueError:
        mois, annee = now.month, now.year

    # 🔹 Tri (sécurisé) depuis l’URL (?sort=...&dir=asc|desc)
    sort_param = (request.GET.get("sort") or "numero").lower().strip()
    dir_param  = (request.GET.get("dir") or "asc").lower().strip()
    dir_prefix = "-" if dir_param == "desc" else ""

    # Mapping des champs autorisés
    sort_map = {
        "date": "date",
        "montant": "montant_total",
        "magasin": "magasin__nom",
        "categorie": "categorie__nom",
        "numero": "_num",  # numéro_achat casté en int
    }
    sort_field = sort_map.get(sort_param, "_num")

    # 🔹 Filtrage selon la période choisie
    depenses_qs = (
        Depense.objects.filter(
            societe_slug=slug,
            date__year=annee,
            date__month=mois
        )
        .select_related("categorie", "magasin")
        .annotate(_num=Cast("numero_achat", IntegerField()))
    )

    # 🔹 Application de l’ordre
    order_by_fields = [f"{dir_prefix}{sort_field}", "id"]
    depenses = depenses_qs.order_by(*order_by_fields)

    total_mois = depenses.filter(annulee=False).aggregate(total=models.Sum("montant_total"))["total"] or 0

    return render(
        request,
        "depensier/home_liste.html",
        {
            "SOCIETE_SLUG": societe_slug,
            "depenses": depenses,
            "total_mois": total_mois,
            "mois": mois,
            "annee": annee,
            "sort": sort_param,
            "dir": dir_param,
        },
    )


# ========== VUE ANNUELLE ==========
def depensier_annee(request, societe_slug=None):
    slug = (societe_slug or "").strip()
    now = timezone.now()
    annee = request.GET.get("y")
    try:
        annee = int(annee) if annee else now.year
    except ValueError:
        annee = now.year

    totaux = []
    for m in range(1, 13):
        total = (
            Depense.objects
            .filter(societe_slug=slug, date__year=annee, date__month=m)
            .filter(annulee=False)
            .aggregate(total=models.Sum("montant_total"))
        )["total"] or 0
        totaux.append(float(total))

    return render(
        request,
        "depensier/annee.html",
        {"SOCIETE_SLUG": societe_slug, "annee": annee, "totaux": totaux},
    )

# ========== INLINE — Création Dépense ==========
@require_POST
@transaction.atomic
def inline_depense_create(request, societe_slug=None):
    form = DepenseInlineForm(request.POST, societe_slug=societe_slug)
    if form.is_valid():
        depense = form.save(commit=False)
        depense.societe_slug = (societe_slug or "").strip()
        depense.save()

        # A3 — Portes : création inline
        try:
            portes_update(
                depense,
                "create_inline",
                {"sous_slug": getattr(depense, "sous_slug", "") or ""}
            )
        except Exception:
            pass  # soft-fail

        row_html = render_to_string(
            "depensier/partials/_depense_row.html", {"d": depense}, request=request
        )
        return JsonResponse({"ok": True, "row_html": row_html})

    form_html = render_to_string(
        "depensier/partials/_depense_form_inline.html",
        {"form": form, "SOCIETE_SLUG": societe_slug},
        request=request,
    )
    return JsonResponse({"ok": False, "form_html": form_html})


# ========== INLINE — Upload Justificatif ==========
@require_POST
@transaction.atomic
def inline_justificatif_upload(request, societe_slug=None):
    form = JustificatifForm(request.POST, request.FILES)
    if not form.is_valid():
        form_html = render_to_string(
            "depensier/partials/_justificatif_form_inline.html",
            {"form": form, "SOCIETE_SLUG": societe_slug},
            request=request,
        )
        return JsonResponse({"ok": False, "form_html": form_html})

    depense_id = request.POST.get("depense_id")
    if not depense_id:
        latest_dep = Depense.objects.filter(
            societe_slug=(societe_slug or "").strip()
        ).order_by("-id").first()
        depense_id = latest_dep.id if latest_dep else None
    if not depense_id:
        return JsonResponse({"ok": False, "error": "Aucune dépense à rattacher."})

    depense = Depense.objects.filter(
        pk=depense_id, societe_slug=(societe_slug or "").strip()
    ).first()
    if not depense:
        return JsonResponse({"ok": False, "error": "Dépense introuvable."})

    j = form.save(commit=False)
    j.depense = depense
    j.save()
    row_html = render_to_string(
        "depensier/partials/_justificatif_row.html", {"j": j}, request=request
    )
    return JsonResponse({"ok": True, "row_html": row_html})


# ========== INLINE — Magasin ==========
@require_POST
@transaction.atomic
def inline_magasin_create(request, societe_slug=None):
    slug = (societe_slug or "").strip()
    nom = (request.POST.get("nom") or "").strip()
    ville = (request.POST.get("ville") or "").strip()
    pays = (request.POST.get("pays") or "").strip()
    if not nom:
        return JsonResponse({"ok": False, "error": "Le nom du magasin est requis."})
    magasin, created = Magasin.objects.get_or_create(
        societe_slug=slug,
        nom__iexact=nom,
        defaults={"nom": nom, "ville": ville or None, "pays": pays or None},
    )
    option_value = magasin.nom
    option_html = f'<option value="{option_value}"></option>'
    return JsonResponse(
        {"ok": True, "option_value": option_value, "option_html": option_html, "created": created}
    )


# ========== VA-01 — Hint Magasin ==========
@login_required
def hint_magasin(request, societe_slug=None, nom=None):
    slug = (societe_slug or "").strip()
    nom_q = (nom or "").strip()
    if not slug or not nom_q:
        return render(request, "depensier/partials/_magasin_hint.html", {})
    qs = Depense.objects.filter(
        societe_slug=slug, magasin__nom__iexact=nom_q
    ).select_related("magasin", "categorie")
    last_dep = qs.order_by("-date", "-id").first()
    biggest = qs.order_by("-montant_total", "-id").first()
    ctx = {"nom_magasin": nom_q, "last_dep": last_dep, "biggest": biggest}
    html = render_to_string("depensier/partials/_magasin_hint.html", ctx, request=request)
    return HttpResponse(html)


# ========== LISTE SIMPLE ==========
def depensier_liste_simple(request, societe_slug=None):
    return depensier_home(request, societe_slug)


# ========== OCR — Upload + extraction (Google Document AI) ==========
@require_http_methods(["GET", "POST"])
@transaction.atomic
def ocr_upload(request, societe_slug=None):
    # … (inchangé) …
    # (bloc complet identique à ta version v6.7)
    # … (inchangé) …
    # (pour concision, la partie OCR détaillée reste telle quelle)
    # … (inchangé) …
    pass  # <-- garde ton implémentation existante ici


# ====== TRADUCTION — Justificatif (B2) ======
def traduire_justificatif(request, societe_slug=None, depense_id=None, lang="fr"):
    # … inchangé …
    pass


# ====================================================
#  C2 — Webhooks Entrants (Mail / WhatsApp)
#  C4 — Confirmation WhatsApp
#  D1 — Propagation sous_slug (chantiers) + Portes
# ====================================================

def _check_webhook_auth(request) -> bool:
    # … inchangé …
    pass

def _extract_sous_slug(request):
    # … inchangé …
    pass

@csrf_exempt
@require_http_methods(["POST"])
@transaction.atomic
def inbox_mail_webhook(request, societe_slug=None):
    # … inchangé …
    pass

@csrf_exempt
@require_http_methods(["POST"])
@transaction.atomic
def inbox_whatsapp_webhook(request, societe_slug=None):
    # … inchangé …
    pass
