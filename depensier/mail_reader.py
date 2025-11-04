# ====================================================
#   Projet      : LancriGroup
#   Module      : Depensier
#   Fichier     : mail_reader.py
#   Auteur      : Nathalie
#   Ticket      : 3.4.5 — Transfert automatique e-mail → OCR
#   Version     : v1.0
#   Créé le     : 31-10-2025 🕓 10h25 (Europe/Madrid)
#   Description : Lecture des mails entrants (IMAP) et sauvegarde
#                 automatique des pièces jointes PDF/JPG/PNG pour OCR.
#   Chemin      : C:\Users\Guy\LancriGroup\depensier\mail_reader.py
# ====================================================

import imaplib
import email
from email.header import decode_header
from pathlib import Path
import os

# ========= PARAMÈTRES =========
IMAP_SERVER = "imap.gmail.com"          # à adapter
EMAIL_USER = "ocr@lancrigroup.com"      # à adapter
EMAIL_PASS = "mot_de_passe_application" # mot de passe applicatif sécurisé
SAVE_DIR = Path(r"C:\Users\Guy\LancriGroup\media\ocr_inbox")

# ========= LECTURE =========
def fetch_attachments(limit=10):
    """
    Télécharge les pièces jointes récentes (PDF/JPG/PNG)
    et les enregistre dans SAVE_DIR pour traitement OCR.
    """
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_USER, EMAIL_PASS)
    mail.select("inbox")

    status, data = mail.search(None, "(UNSEEN)")
    if status != "OK":
        return []

    attachments = []
    for num in data[0].split()[:limit]:
        _, msg_data = mail.fetch(num, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])

        subject, encoding = decode_header(msg.get("Subject"))[0]
        if isinstance(subject, bytes):
            subject = subject.decode(encoding or "utf-8", errors="ignore")

        for part in msg.walk():
            filename = part.get_filename()
            if not filename:
                continue
            fname, enc = decode_header(filename)[0]
            if isinstance(fname, bytes):
                fname = fname.decode(enc or "utf-8", errors="ignore")

            ext = os.path.splitext(fname)[1].lower()
            if ext not in [".pdf", ".jpg", ".jpeg", ".png"]:
                continue

            filepath = SAVE_DIR / fname
            with open(filepath, "wb") as f:
                f.write(part.get_payload(decode=True))
            attachments.append(filepath)

        mail.store(num, "+FLAGS", "\\Seen")

    mail.logout()
    return attachments


if __name__ == "__main__":
    files = fetch_attachments()
    print(f"{len(files)} fichier(s) reçu(s) pour OCR :")
    for f in files:
        print(" -", f)
