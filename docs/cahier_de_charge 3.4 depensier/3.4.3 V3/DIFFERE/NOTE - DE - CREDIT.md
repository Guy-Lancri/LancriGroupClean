Parfait, Guy 👌
Tu n’as **quasiment rien à corriger** — ton texte est clair, logique et structuré.
Je te fais juste un léger **ajustement technique** (et un mot ou deux à clarifier) pour que ce soit limpide et prêt à être intégré dans ta note `.md` :

---

## 🎯 Objectif

Définir les **portes logiques** et l’**affichage visuel** des états d’achat avant activation des canaux automatiques (**OCR**, **mail**, **WhatsApp**).

---

## 🧱 États et affichage

| Cas                     | Description                               | Couleur / Style         | Icône / Marque        | Action                                   | Inclusion dans totaux |                 |                 |          |                                |           |
| ----------------------- | ----------------------------------------- | ----------------------- | --------------------- | ---------------------------------------- | --------------------- | --------------- | --------------- | -------- | ------------------------------ | --------- |
| **Achat valide**        | Achat normal sans anomalie                | Texte noir              | —                     | —                                        | ✅ Oui                 |                 |                 |          |                                |           |
| **Annulé**              | Achat erroné, doublon, ou mauvaise saisie | Rouge vif, “R” à gauche | 🟥 R (Retour interne) | Menu déroulant `{ Achat erroné           | Doublon               | Mauvais montant | Mauvais magasin | Test OCR | Autre... }` + note obligatoire | ❌ Non (0) |
| **Note de crédit (NC)** | Correction financière liée à une facture  | Vert gras, signe “–”    | 📄 NC                 | Relie : `NC 2025-029 → Facture 2025-011` | ✅ Oui (soustraction)  |                 |                 |          |                                |           |

---

## ⚙️ Portes logiques

| Porte | Condition                                                   | Action                                                     | Statut suivant |
| ----- | ----------------------------------------------------------- | ---------------------------------------------------------- | -------------- |
| **A** | OCR détecte un achat existant (même n° ou empreinte SHA256) | Bloque création + message “Doublon détecté”                | Achat existant |
| **B** | Achat marqué “Annulé”                                       | Ligne rouge, exclue des totaux                             | Inactif        |
| **C** | Création de NC                                              | Crée ligne liée (montant négatif, vert gras)               | Retour         |
| **D** | Suppression / remplacement de justificatif                  | Note requise + verrou du fichier (lecture seule) → Archivé | Archivé        |

---

## 🔗 Numérologie et liaisons

| Type           | Exemple                          | Relation                |
| -------------- | -------------------------------- | ----------------------- |
| **Facture**    | `0000011`                        | Achat d’origine         |
| **NC**         | `NC 2025-029 → Facture 2025-011` | Somme négative          |
| **Annulation** | `0000018`                        | Annulé, équivaut à zéro |

---

## 🔮 Étapes suivantes

* [ ] Vérification du modèle `models.py` → ajout des champs `annulee`, `retour_de`, `motif_annulation`.
* [ ] Test du flux complet visuel.
* [ ] Activation OCR + canaux photo / mail.

---

Souhaites-tu que je t’en fasse la **version Markdown prête à copier** dans ton dossier
📂 `C:\Users\Guy\LancriGroup\docs\dossier_md\tickets\3.4.5_V9_retour_annule.md` ?
N° du ticket 3.4.5 — test

Voici la **note différée (.md)** prête à coller et ranger.

---

# 📄 Note différée — Tuiles & Aide visuelle (bulle moderne)

**Ticket :** 3.4.5
**Module :** Dépensier (liste)
**But :** Clarifier l’UI des **tuiles** et ajouter une **Aide rapide** (panneau enrichi), avant branchement OCR/mail/WhatsApp.

---

## 1) Tuiles (colonne gauche)

| Tuile (label)                             | Action                           | Lien / Clic                               | Remarques                 |
| ----------------------------------------- | -------------------------------- | ----------------------------------------- | ------------------------- |
| 🔎 Recherche                              | (placeholder pour v2)            | `href="#"`                                | À activer plus tard       |
ℹ️ **Aide rapide Dépensier** *(nouvelle)* | Ouvre le panneau d’aide au centre de l'écran| `javascript:void(0)`                      | Id `tile-aide`            |
| ➕ **Ajouter une dépense & magasin**       | Dépôt photo/scan (création auto) | `/s/{SOCIETE_SLUG}/depensier/ocr/upload/` | Photo ⇒ OCR ⇒ ligne créée |
| 
| 📅 Planning de Gantt                      | (placeholder)                    | `href="#"`                                | —                         |
| 📈 Graphique                              | (placeholder)                    | `href="#"`                                | —                         |
| 📄 OCR / dépôt justificatif               | Accès direct upload              | `/s/{SOCIETE_SLUG}/depensier/ocr/upload/` | Raccourci doublon (utile) |

**Icône d’aide :**
`C:\Users\Guy\LancriGroup\dashboard\static\dashboard\icons\aide.png`

---

## 2) Insertion minimale dans `home_liste.html`

**Remplacement de la tuile “Ajouter un magasin” par Aide rapide :**

```html
<a id="tile-aide" class="tile-btn" href="javascript:void(0)">
  <img src="{% static 'dashboard/icons/aide.png' %}" alt="Aide rapide" style="width:22px;height:22px;">
  <span>Aide rapide Dépensier</span>
</a>
```

**Renommer “Ajouter une dépense” → “Ajouter une dépense & magasin” :**

```html
<a id="tile-ajout-depense" class="tile-btn" href="/s/{{ SOCIETE_SLUG }}/depensier/ocr/upload/">
  <span class="tile-emoji">➕</span><span>Ajouter une dépense &amp; magasin</span>
</a>
```

---

## 3) Panneau d’aide — **version enrichie (bulle moderne)**

### 3.1. CSS à ajouter dans le `<style>` de `home_liste.html`

```css
.info-panel{
  display:none; margin:12px 0 16px;
  background: #eef5ff;           /* bleu pâle */
  border: 1px solid #cfe0ff;
  border-radius: 14px;
  padding: 14px 16px;
  box-shadow: 0 6px 18px rgba(30,60,120,.10);
}
.info-panel h3{
  margin:0 0 8px; font-size:15px; color:#1f3b7a; font-weight:800;
}
.info-panel p{ margin:6px 0; font-size:13px; color:#223; }
.info-panel .tip{
  display:flex; gap:8px; align-items:flex-start;
  background:#fff; border:1px dashed #cfe0ff; padding:10px 12px; border-radius:12px;
}
```

### 3.2. Script d’ouverture (à la fin de `home_liste.html`)

```html
<script>
(function(){
  const info = document.getElementById('info-panel');
  function showHelp(){
    info.style.display = 'block';
    info.innerHTML = `
      <h3>ℹ️ Aide rapide Dépensier</h3>
      <p class="tip">📸 <b>Une dépense = une photo</b> de ticket ou facture. Envoyez-la via <i>OCR / Dépôt justificatif</i> : la ligne est créée automatiquement.</p>
      <p>🟥 <b>Annulé</b> : choisissez le motif dans la catégorie ( { Achat erroné | Doublon | Mauvais montant | Mauvais magasin | Test OCR | Ajout d'une note vocale | Autre... } ) → la ligne passe en rouge et sort des totaux.</p>
      <p>🟩 <b>Note de crédit (NC)</b> : créez une ligne liée en négatif (vert gras) et reliez-la à la facture (ex. <i>NC 2025-029 → Facture 2025-011</i>).</p>
      <p>🗂️ <b>Justificatifs</b> : en cas d’annulation, le document est <i>archivé</i> (lecture seule) pour la traçabilité.</p>
    `;
    info.scrollIntoView({behavior:'smooth', block:'start'});
  }
  const aide = document.getElementById('tile-aide');
  if (aide) aide.addEventListener('click', e => { e.preventDefault(); showHelp(); });
})();
</script>
```

---

## 4) Rappels visuels (liste Dépensier)

* **Achat valide :** texte noir.
* **Annulé :** ligne rouge, marque **R**, **hors totaux** (motif obligatoire).
* **NC :** montant **vert gras** avec signe `–`, libellé *NC n° → facture n°*, **déduit** des totaux.
* **Actions ➕/➖** : **non affichées** dans la liste (option 2 “pro”), actions via menu/tuile.

---

## 5) Checklist d’intégration

* [ ] Icône `aide.png` présent dans `dashboard/icons/`.
* [ ] Tuile “Aide rapide Dépensier” insérée (id `tile-aide`).
* [ ] Lien “Ajouter une dépense & magasin” pointe vers `/ocr/upload/`.
* [ ] CSS **bulle d’aide** ajouté dans `<style>`.
* [ ] Script d’ouverture ajouté en bas du fichier.
* [ ] Test : clic sur la tuile → panneau bleu s’affiche.

---

## 6) Suite

* Activer les **portes** (Annulé / NC / anti-doublon) dans `models.py`.
* Affiner OCR (montant, date, magasin).
* Brancher canaux **mail/WhatsApp** après validation UI.

---

Si tu veux, je peux aussi te fournir la **version compacte** (sans explications), pour le dossier “CDC – VA”.
