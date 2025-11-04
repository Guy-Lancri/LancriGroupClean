# ====================================================
#  Projet   : LancriGroup
#  Module   : google_services (OCR)
#  Fichier  : document_ai.py
#  Auteur   : Nathalie
#  Ticket   : 3.4.5 — Dépensier (Google OCR)
#  Version  : v1.1
#  Créé le  : 29-10-2025 10h45 (Europe/Madrid) 🕓
#   Modifié : 29-10-2025 20h20
#  Description :
#    Lecture OCR via Google Document AI (Invoice Parser).
#    Renvoie {montant, date, magasin, blocks, raw_text, debug}.
#    - montant : float (EUR si possible)
#    - date    : datetime.date ou None
#    - magasin : str (fournisseur)
#    - blocks  : liste de dicts {text, bbox} pour surcouche PDF
#    - raw_text: texte brut
#    - debug   : dict (entités extraites)
#  Prérequis :
#    - Clé de service GCP JSON présente :
#        C:\Users\Guy\LancriGroup\secrets\gcp_sa.json
#  Chemin   : C:\Users\Guy\LancriGroup\google_services\document_ai.py
# ====================================================

from __future__ import annotations

import os
import datetime as _dt
from typing import Dict, Any, List, Optional, Tuple

# ====================================================
#   CONFIGURATION OCR (Google Document AI)
# ====================================================

PROJECT_ID = "388166857619"
LOCATION = "eu"  # région du processeur
PROCESSOR_ID = "9cfa03521f4ceb17"
ENDPOINT = (
    f"https://{LOCATION}-documentai.googleapis.com/v1/projects/"
    f"{PROJECT_ID}/locations/{LOCATION}/processors/{PROCESSOR_ID}:process"
)

# Chemin de la clé de service Google (JSON)
os.environ.setdefault(
    "GOOGLE_APPLICATION_CREDENTIALS",
    r"C:\Users\Guy\LancriGroup\secrets\gcp_sa.json",
)

# Django settings (optionnel)
try:
    from django.conf import settings  # noqa
except Exception:
    settings = None  # type: ignore

# Google Document AI
from google.cloud import documentai_v1 as documentai


# ---------------------------
# Helpers
# ---------------------------

def _norm_amount(s: str) -> Optional[float]:
    """
    Convertit '1 234,56' ou '1,234.56' en float 1234.56.
    """
    if not s:
        return None
    s = s.strip()
    s = s.replace("€", "").replace("$", "").replace("EUR", "").replace("eur", "").strip()
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", ".")
    s = s.replace("\u00A0", "").replace(" ", "")
    try:
        return float(s)
    except Exception:
        return None


def _first_nonempty(*vals) -> Optional[str]:
    for v in vals:
        if v and str(v).strip():
            return str(v).strip()
    return None


def _entity_text(ent: documentai.Document.Entity, doc: documentai.Document) -> str:
    """
    Récupère le texte réel d'une entité à partir de sa mention (text anchor).
    """
    if not ent.text_anchor.text_segments:
        return ""
    out = []
    for seg in ent.text_anchor.text_segments:
        start = int(seg.start_index or 0)
        end = int(seg.end_index or 0)
        out.append(doc.text[start:end])
    return "".join(out).strip()


def _entity_bbox(ent: documentai.Document.Entity) -> Optional[List[Tuple[float, float]]]:
    """
    Boîte (quadrilatère) normalisée de l'entité (x,y) en [0..1], si dispo.
    """
    if not ent.page_anchor.page_refs:
        return None
    pref = ent.page_anchor.page_refs[0]
    if not pref.bounding_poly or not pref.bounding_poly.normalized_vertices:
        return None
    vs = pref.bounding_poly.normalized_vertices
    return [(v.x or 0.0, v.y or 0.0) for v in vs]


def _parse_date(s: str) -> Optional[_dt.date]:
    s = (s or "").strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y/%m/%d"):
        try:
            return _dt.datetime.strptime(s, fmt).date()
        except Exception:
            continue
    import re
    months = {
        # fr
        "JANVIER": 1, "FÉVRIER": 2, "FEVRIER": 2, "MARS": 3, "AVRIL": 4, "MAI": 5, "JUIN": 6,
        "JUILLET": 7, "AOÛT": 8, "AOUT": 8, "SEPTEMBRE": 9, "OCTOBRE": 10, "NOVEMBRE": 11, "DÉCEMBRE": 12, "DECEMBRE": 12,
        # es
        "ENERO": 1, "FEBRERO": 2, "MARZO": 3, "ABRIL": 4, "MAYO": 5, "JUNIO": 6, "JULIO": 7,
        "AGOSTO": 8, "SEPTIEMBRE": 9, "SETIEMBRE": 9, "OCTUBRE": 10, "NOVIEMBRE": 11, "DICIEMBRE": 12,
    }
    m = re.search(r"\b(\d{1,2})\s+([A-ZÉÊÎÔÛÀÂÄËÏÖÜ]+)\s+(\d{4})\b", s.upper())
    if m and m.group(2) in months:
        try:
            return _dt.date(int(m.group(3)), months[m.group(2)], int(m.group(1)))
        except Exception:
            return None
    return None


# ---------------------------
# Client & traitement
# ---------------------------

def _get_docai_client() -> documentai.DocumentProcessorServiceClient:
    """
    Client Document AI régional (eu -> eu-documentai.googleapis.com).
    """
    client_options = {"api_endpoint": f"{LOCATION}-documentai.googleapis.com"}
    return documentai.DocumentProcessorServiceClient(client_options=client_options)


def _process_with_document_ai(file_path: str) -> documentai.Document:
    """
    Envoie le fichier à Google Document AI et renvoie le Document parsé.
    Supporte PDF / JPG / PNG.
    """
    client = _get_docai_client()
    name = client.processor_path(project=PROJECT_ID, location=LOCATION, processor=PROCESSOR_ID)

    with open(file_path, "rb") as f:
        content = f.read()

    low = file_path.lower()
    if low.endswith(".pdf"):
        mime = "application/pdf"
    elif low.endswith(".png"):
        mime = "image/png"
    else:
        mime = "image/jpeg"

    raw_document = documentai.RawDocument(content=content, mime_type=mime)
    request = documentai.ProcessRequest(name=name, raw_document=raw_document)
    result = client.process_document(request=request)
    return result.document


# ---------------------------
# Extraction des champs
# ---------------------------

def _extract_invoice_entities(doc: documentai.Document) -> Dict[str, Any]:
    """
    Parcourt entities et indexe par 'type' (ou 'normalized_value').
    Les noms usuels : supplier_name, invoice_date, total_amount, currency, etc.
    """
    data = {
        "supplier_name": None,
        "invoice_date": None,
        "total_amount": None,
        "currency_code": None,
    }
    debug: Dict[str, List[str]] = {}
    if not getattr(doc, "entities", None):
        return data, debug  # type: ignore[return-value]

    for ent in doc.entities:
        etype = (ent.type_ or "").lower()
        nname = (ent.normalized_value.text or "").strip() if ent.normalized_value else ""
        text = _entity_text(ent, doc)
        debug.setdefault(etype or "unknown", []).append(text or nname)

        if etype in ("supplier", "supplier_name", "merchant_name", "seller_name"):
            data["supplier_name"] = data["supplier_name"] or text or nname

        if etype in ("invoice_date", "date", "issue_date", "purchase_date"):
            data["invoice_date"] = data["invoice_date"] or (nname or text)

        if etype in ("total_amount", "grand_total", "amount_due", "total_net", "total_gross"):
            cand = nname or text
            amt = _norm_amount(cand)
            if amt is not None:
                if data["total_amount"] is None or amt > float(data["total_amount"]):
                    data["total_amount"] = amt

        if etype in ("currency", "currency_code", "total_currency"):
            cc = (nname or text or "").strip().upper()
            if cc:
                data["currency_code"] = cc

    return data, debug  # type: ignore[return-value]


def _collect_blocks_for_overlay(doc: documentai.Document) -> List[Dict[str, Any]]:
    """
    Prépare une liste de blocs {text, bbox, page} pour une future surcouche PDF.
    bbox = liste [(x,y), ...] normalisée (0..1).
    """
    blocks: List[Dict[str, Any]] = []
    if not getattr(doc, "entities", None):
        return blocks

    for ent in doc.entities:
        text = _entity_text(ent, doc)
        bbox = _entity_bbox(ent)
        page = ent.page_anchor.page_refs[0].page if ent.page_anchor and ent.page_anchor.page_refs else 0
        if text and bbox:
            blocks.append({"text": text, "bbox": bbox, "page": page})
    return blocks


# ---------------------------
# API publique
# ---------------------------

def parse_invoice(file_path: str) -> Dict[str, Any]:
    """
    Traite un justificatif (PDF/JPG/PNG) avec Document AI et renvoie un dict :
      {
        "montant": float,
        "date": datetime.date | None,
        "magasin": str | None,
        "blocks": [ {text, bbox, page}, ... ],
        "raw_text": str,
        "debug": dict
      }
    """
    doc = _process_with_document_ai(file_path)

    raw_text = doc.text or ""
    fields, debug = _extract_invoice_entities(doc)

    if isinstance(fields.get("total_amount"), (int, float)):
        montant = float(fields["total_amount"])
    else:
        montant = _norm_amount(str(fields.get("total_amount") or "")) or 0.0

    date_val = _parse_date(str(fields.get("invoice_date") or ""))
    magasin = _first_nonempty(fields.get("supplier_name"))

    blocks = _collect_blocks_for_overlay(doc)

    return {
        "montant": montant,
        "date": date_val,
        "magasin": magasin,
        "blocks": blocks,
        "raw_text": raw_text,
        "debug": debug,
    }


# ---------------------------
# CLI simple (optionnel)
# ---------------------------

if __name__ == "__main__":
    import sys as _sys
    if len(_sys.argv) < 2:
        print("Usage: python document_ai.py <chemin_fichier.pdf|jpg|png>")
        raise SystemExit(1)
    fp = _sys.argv[1]
    out = parse_invoice(fp)
    print("== Résultat ==")
    for k, v in out.items():
        if k in ("raw_text",):
            print(f"- {k}: {len(str(v))} caractères")
        elif k == "blocks":
            print(f"- {k}: {len(v)} blocs")
        else:
            print(f"- {k}: {v}")
