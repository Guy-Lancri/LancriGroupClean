Parfait ☕🙂
Alors voici ton document officiel **`process_traduction_juree.md`**, prêt à placer dans :

```
C:\Users\Guy\LancriGroup\docs\process_traduction_juree.md
```

---

# 📘 **Processus de Traduction Jurée – LancriGroup**

**Projet :** LancriGroup
**Module :** Dépensier / OCR & Traduction
**Ticket :** 3.4.5 — Tests
**Version :** v1.0
**Rédaction :** Nathalie
**Date :** 29/10/2025

---

## 🧭 **Objectif**

Assurer la **traduction automatique et jurée** des documents (factures, actes, justificatifs)
tout en garantissant la **conformité visuelle et juridique** des fichiers originaux.

---

## 🔒 **Portes fonctionnelles**

|   #  | Porte                       | État                        | Description                                                    | Action                               |
| :--: | --------------------------- | --------------------------- | -------------------------------------------------------------- | ------------------------------------ |
|  1️⃣ | `porte_traduction`          | 🟩 Ouverte                  | L’utilisateur choisit langue & type (auto/jurée)               | Active l’étape suivante              |
|  2️⃣ | `porte_paiement_client`     | 🟧 En attente               | Devis affiché → paiement → validation                          | Ferme après réception du paiement    |
|  3️⃣ | `porte_brouillon`           | 🟩 Auto                     | Génération Google Traduction + PDF v0 avec filigrane rouge     | Déclenche QA1                        |
|  4️⃣ | `porte_QA1`                 | 🟨 Vérif                    | QA Google (orthographe, back-translation, montants, IBAN, TVA) | Génère rapport PDF QA1               |
|  5️⃣ | `porte_envoi_traducteur`    | 🔴 Fermée tant que QA1 ≠ OK | Envoi au traducteur juré (v0 + QA1) dès validation             | Ouvre à la réception                 |
|  6️⃣ | `porte_brouillon_jure`      | 🟧 En cours                 | Brouillon juré v1 reçu                                         | Lance QA2                            |
|  7️⃣ | `porte_QA2`                 | 🟨 Vérif finale             | QA Google sur version jurée                                    | Compare original ↔ traduction finale |
|  8️⃣ | `porte_correction`          | 🔁 Boucle                   | Si erreurs détectées → renvoi traducteur                       | Relance boucle jusqu’à QA2 OK        |
|  9️⃣ | `porte_validation`          | 🟩 Valide                   | PDF juré signé numériquement                                   | Passe en “livrable prêt”             |
|  🔟  | `porte_livraison`           | 🟢 Livraison client         | Mail auto avec : Original + PDF juré + journal QA              |                                      |
| 11️⃣ | `porte_paiement_traducteur` | 🟦 Auto                     | Facture traducteur générée & payée auto                        | Fin du cycle                         |

---

## 🧩 **Flux visuel (ASCII)**

```
[Demande] → [Paiement] → [Brouillon Google]
     ↓              ↓
 [QA1] → [Traducteur Juré] → [QA2]
     ↓              ↓
 [Correction] ↻ [Validation] → [Livraison Client]
                                     ↓
                               [Paiement Traducteur]
```

---

## 🌍 **Langues supportées**

| Code | Langue                              | Type          |
| ---- | ----------------------------------- | ------------- |
| fr   | Français                            | Standard      |
| es   | Espagnol                            | Standard      |
| en   | Anglais                             | Standard      |
| nl   | Néerlandais                         | Standard      |
| de   | Allemand                            | Standard      |
| zh   | Chinois (prévu via API Document AI) | Option future |

---

## 🖋️ **Mentions légales**

* Filigrane automatique :

  > *« Traduction automatique à titre informatif — non officielle »* (dans la langue choisie)
* Mention finale (PDF juré) :

  > *« Traduction certifiée conforme à l’original — signée numériquement »*
* Mention optionnelle :

  > *« Original disponible sur demande »* (gris si inactif, noir si actif)

---

## 💬 **Modèles de mail**

**📤 Client :**

> Bonjour,<br>
> Votre traduction jurée est prête.
> Vous trouverez en pièces jointes :
> – le document original,<br>
> – la traduction certifiée,<br>
> – le rapport de contrôle qualité.<br><br>
> L’équipe LancriGroup Traductions

**📥 Traducteur :**

> Bonjour,<br>
> Vous avez reçu une nouvelle demande de traduction jurée.<br>
> Dossier joint : Original + Brouillon Google + Rapport QA1.<br>
> Merci de renvoyer votre version signée sous 72h à 7 jours maximum.<br><br>
> L’équipe LancriGroup Traductions

---

## 💶 **Cycle financier**

1️⃣ Paiement client → avant lancement.
2️⃣ Traduction jurée livrée → FV traducteur émise et payée auto.
3️⃣ Comptabilité : écritures auto (achat/prestation + encaissement).

---

Souhaites-tu que je te fasse aussi le **diagramme couleur vertical (ASCII avec portes colorées)** à coller dans ton cahier de charge V3.4 — pour la section “Services linguistiques intégrés” ?
