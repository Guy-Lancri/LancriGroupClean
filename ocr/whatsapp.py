# ====================================================
#   Projet      : LancriGroup
#   Module      : OCR / Passerelle WhatsApp
#   Fichier     : whatsapp.py
#   Auteur      : Nathalie (pour Guy / Bernard)
#   Ticket      : 3.4.5 — tests
#   Version     : v1.0
#   Créé le     : 03-11-2025 06h45 (Europe/Madrid) 🕓
#   Dernière modif : 03-11-2025 06h45 (Europe/Madrid) 🕓
#   Description : Gabarits messages sortants FR/ES + logique d’envoi
#                 (OK = aucun message ; Incomplet / Doublon / OCR échec = message)
#   Chemin      : C:\Users\Guy\LancriGroup\ocr\whatsapp.py
# ====================================================

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, Any, List

# ===== Statuts OCR / création dépense =====
class OCRStatus(str, Enum):
    OK = "OK"                 # Dépense créée
    INCOMPLETE = "INCOMPLETE" # Donnée manquante
    DUPLICATE = "DUPLICATE"   # Doublon détecté
    OCR_FAIL = "OCR_FAIL"     # Photo illisible / OCR KO

# ===== Résultat OCR minimal pour décider du message sortant =====
@dataclass
class OCRResult:
    status: OCRStatus
    expense_id: Optional[str] = None
    amount: Optional[str] = None   # ex "123,45 €"
    date: Optional[str] = None     # ex "14/05/2025"
    store: Optional[str] = None    # ex "Carrefour"
    missing_fields: Optional[List[str]] = None  # ["date","total","numero"]...
    duplicate_date: Optional[str] = None        # ex "14/05/2025"
    language: Optional[str] = None              # "FR" / "ES" (profil contact / détection)

# ===== Textes FR / ES (courts) =====
MESSAGES = {
    "FR": {
        "OK":        "Facture enregistrée — {amount} · {date} · {store}. Ref: {id}.",
        "INCOMPLETE":"Facture incomplète — précisez {missing}. Ref: {id}.",
        "DUPLICATE": "Déjà enregistré le {dup_date} · Ref: {id}.",
        "OCR_FAIL":  "Photo illisible — renvoyez une photo plus nette (vue entière).",
        "ACK":       "Bien reçu — en cours.",
        "AIDE":      "Conseils photo : capture entière, bien lisible, sans reflet.",
        "STATUT":    "Derniers envois : {summary}.",
        "STOP_OK":   "Accusés WhatsApp désactivés. Vous pouvez réactiver via email."
    },
    "ES": {
        "OK":        "Factura registrada — {amount} · {date} · {store}. Ref: {id}.",
        "INCOMPLETE":"Factura incompleta — indique {missing}. Ref: {id}.",
        "DUPLICATE": "Ya registrado el {dup_date} · Ref: {id}.",
        "OCR_FAIL":  "Foto ilegible — envíe una foto más clara (vista completa).",
        "ACK":       "Recibido — en proceso.",
        "AIDE":      "Consejos: foto completa, legible, sin reflejos.",
        "STATUT":    "Últimos envíos: {summary}.",
        "STOP_OK":   "Acuses por WhatsApp desactivados. Puede reactivar por email."
    }
}

# ===== Commandes utilisateur =====
COMMANDS = ("STATUT", "AIDE", "STOP")

# ===== Règles : pas de message si OK =====
SEND_WHEN_OK = False

# ===== Débit / anti-spam (à connecter au journal si besoin) =====
MAX_REPLIES_PER_MINUTE = 5

# ===== Détection langue (placeholder : utiliser profil contact si dispo) =====
def choose_lang(preferred: Optional[str]) -> str:
    lang = (preferred or "").upper()
    return "ES" if lang == "ES" else "FR"

# ===== Helpers format =====
def join_missing(fields: Optional[List[str]], lang: str) -> str:
    if not fields:
        return "donnée manquante" if lang == "FR" else "dato faltante"
    mapping_fr = {"date":"date","total":"total","numero":"n°"}
    mapping_es = {"date":"fecha","total":"monto","numero":"n°"}
    m = mapping_es if lang == "ES" else mapping_fr
    return ", ".join(m.get(x, x) for x in fields)

# ===== Construction du message final selon statut =====
def build_outgoing_message(res: OCRResult) -> Dict[str, Any]:
    lang = choose_lang(res.language)
    tx = MESSAGES[lang]

    if res.status == OCRStatus.OK:
        if not SEND_WHEN_OK:
            return {"send": False, "text": None, "lang": lang}
        text = tx["OK"].format(amount=res.amount or "—",
                               date=res.date or "—",
                               store=(res.store or "—"),
                               id=res.expense_id or "—")
        return {"send": True, "text": text, "lang": lang}

    if res.status == OCRStatus.INCOMPLETE:
        missing = join_missing(res.missing_fields, lang)
        text = tx["INCOMPLETE"].format(missing=missing, id=res.expense_id or "—")
        return {"send": True, "text": text, "lang": lang}

    if res.status == OCRStatus.DUPLICATE:
        text = tx["DUPLICATE"].format(dup_date=res.duplicate_date or "—",
                                      id=res.expense_id or "—")
        return {"send": True, "text": text, "lang": lang}

    if res.status == OCRStatus.OCR_FAIL:
        text = tx["OCR_FAIL"]
        return {"send": True, "text": text, "lang": lang}

    # Par défaut, ne rien envoyer
    return {"send": False, "text": None, "lang": lang}

# ===== Accusé "Bien reçu — en cours" si traitement long (>30s) =====
def ack_if_long_processing(lang_hint: Optional[str]) -> Dict[str, Any]:
    lang = choose_lang(lang_hint)
    return {"send": True, "text": MESSAGES[lang]["ACK"], "lang": lang}

# ===== Commandes texte côté utilisateur =====
def handle_command(cmd_raw: str, lang_hint: Optional[str], last_status_summary: str = "") -> Dict[str, Any]:
    cmd = (cmd_raw or "").strip().upper()
    lang = choose_lang(lang_hint)
    tx = MESSAGES[lang]

    if cmd == "AIDE":
        return {"send": True, "text": tx["AIDE"], "lang": lang}
    if cmd == "STATUT":
        return {"send": True, "text": tx["STATUT"].format(summary=last_status_summary or "—"), "lang": lang}
    if cmd == "STOP":
        # La désactivation réelle est à gérer côté persistance profil contact
        return {"send": True, "text": tx["STOP_OK"], "lang": lang}

    # Commande inconnue → aucun envoi
    return {"send": False, "text": None, "lang": lang}

# ===== Point d’entrée logique (à appeler depuis la vue webhook) =====
def decide_outgoing(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Entrée attendue (exemple minimal) :
    payload = {
        "type": "OCR_RESULT" | "COMMAND" | "ACK_REQUEST",
        "language": "FR" | "ES" | None,
        # si type == COMMAND
        "command": "AIDE" | "STATUT" | "STOP",
        "last_status_summary": "OK, KO, ..."  # optionnel
        # si type == OCR_RESULT
        "ocr": {
            "status": "OK"|"INCOMPLETE"|"DUPLICATE"|"OCR_FAIL",
            "expense_id": "DEP-2025-0001",
            "amount": "123,45 €",
            "date": "14/05/2025",
            "store": "Carrefour",
            "missing_fields": ["total","date"],
            "duplicate_date": "14/05/2025"
        }
    }
    """
    ptype = payload.get("type")
    lang_hint = payload.get("language")

    if ptype == "COMMAND":
        return handle_command(payload.get("command", ""), lang_hint, payload.get("last_status_summary",""))

    if ptype == "ACK_REQUEST":
        # À utiliser si le traitement dépasse 30 s
        return ack_if_long_processing(lang_hint)

    if ptype == "OCR_RESULT":
        o = payload.get("ocr") or {}
        res = OCRResult(
            status=OCRStatus(o.get("status","OCR_FAIL")),
            expense_id=o.get("expense_id"),
            amount=o.get("amount"),
            date=o.get("date"),
            store=o.get("store"),
            missing_fields=o.get("missing_fields"),
            duplicate_date=o.get("duplicate_date"),
            language=lang_hint
        )
        return build_outgoing_message(res)

    # Par défaut : ne rien envoyer
    return {"send": False, "text": None, "lang": choose_lang(lang_hint)}

# ===== Exemple d’utilisation (à connecter selon votre framework) =====
if __name__ == "__main__":
    # Démo simple (aucun envoi si OK)
    demo_ok = decide_outgoing({
        "type": "OCR_RESULT",
        "language": "FR",
        "ocr": {"status":"OK","expense_id":"DEP-0001","amount":"45,90 €","date":"02/11/2025","store":"Boulanger"}
    })
    print("OK →", demo_ok)

    demo_inc = decide_outgoing({
        "type": "OCR_RESULT",
        "language": "FR",
        "ocr": {"status":"INCOMPLETE","expense_id":"DEP-0002","missing_fields":["date","total"]}
    })
    print("INCOMPLETE →", demo_inc)

    demo_dup = decide_outgoing({
        "type": "OCR_RESULT",
        "language": "ES",
        "ocr": {"status":"DUPLICATE","expense_id":"DEP-0003","duplicate_date":"14/05/2025"}
    })
    print("DUPLICATE →", demo_dup)

    demo_fail = decide_outgoing({
        "type": "OCR_RESULT",
        "language": "ES",
        "ocr": {"status":"OCR_FAIL"}
    })
    print("OCR_FAIL →", demo_fail)

    demo_cmd = decide_outgoing({"type":"COMMAND","language":"FR","command":"AIDE"})
    print("CMD AIDE →", demo_cmd)
