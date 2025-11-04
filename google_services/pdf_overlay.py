# ====================================================
#   Projet      : LancriGroup
#   Module      : google_services
#   Fichier     : pdf_overlay.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — OCR / Catégories / Paiements
#   Version     : v1.0
#   Créé le     : 30-10-2025
#   Dernière modif : 30-10-2025 🕓 12h45 (Europe/Paris)
#   Description : Copie conforme du PDF avec filigrane rouge (texte)
#                 Sortie : PDF identique + overlay (toutes pages)
# ====================================================

from pathlib import Path
from tempfile import TemporaryDirectory

from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm

# ----------------------------------------------------
# Génère un PDF filigrane texte (transparent, rouge)
# ----------------------------------------------------
def _build_watermark_pdf(text: str, width: float, height: float, out_path: Path) -> None:
    """
    Crée un petit PDF contenant le texte de filigrane centré/diagonal.
    width/height en points (72 dpi).
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(out_path), pagesize=(width, height))
    c.saveState()
    try:
        # Transparence si dispo
        c.setFillAlpha(0.18)
    except Exception:
        pass
    c.setFillColorRGB(0.85, 0.05, 0.05)  # rouge doux
    c.setFont("Helvetica-Bold", 48)
    c.translate(width / 2.0, height / 2.0)
    c.rotate(35)
    c.drawCentredString(0, 0, text)
    c.restoreState()
    c.showPage()
    c.save()


# ----------------------------------------------------
# Applique le filigrane sur toutes les pages du PDF
# ----------------------------------------------------
def overlay_text_watermark(input_pdf: str, output_pdf: str, watermark_text: str = "TRADUCTION — COPIE") -> str:
    """
    Duplique le PDF d'entrée vers output_pdf en ajoutant un filigrane texte rouge
    sur chaque page. Retourne le chemin de sortie.
    """
    src = Path(input_pdf)
    dst = Path(output_pdf)
    dst.parent.mkdir(parents=True, exist_ok=True)

    reader = PdfReader(str(src))
    writer = PdfWriter()

    with TemporaryDirectory() as td:
        # Gabarit filigrane à la taille de la première page (supposée égale aux autres)
        first_page = reader.pages[0]
        w = float(first_page.mediabox.width)
        h = float(first_page.mediabox.height)
        wm_path = Path(td) / "wm.pdf"
        _build_watermark_pdf(watermark_text, w, h, wm_path)

        wm_reader = PdfReader(str(wm_path))
        wm_page = wm_reader.pages[0]

        for i in range(len(reader.pages)):
            page = reader.pages[i]
            # Fusionne le calque filigrane au-dessus de la page
            page.merge_page(wm_page)
            writer.add_page(page)

    # Métadonnées simples
    writer.add_metadata({
        "/Producer": "LancriGroup",
        "/Title": f"{src.name} (+ filigrane)",
        "/Subject": "PDF avec filigrane texte rouge",
    })

    with open(dst, "wb") as f:
        writer.write(f)

    return str(dst)


# ----------------------------------------------------
# Utilitaire simple (exemple d’usage)
# ----------------------------------------------------
def overlay_paid_stamp(input_pdf: str, output_pdf: str) -> str:
    """
    Variante pratique : filigrane 'PAYÉ' rouge.
    """
    return overlay_text_watermark(input_pdf, output_pdf, watermark_text="PAYÉ")
