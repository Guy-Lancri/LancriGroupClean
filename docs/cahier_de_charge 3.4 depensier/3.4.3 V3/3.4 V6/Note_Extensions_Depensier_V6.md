# 🧩 Note CDD — Extensions Dépensier V6  
**Ticket :** 3.4.5 — OCR / Catégories / Garanties / Paiements  
**Date :** 30-10-2025  
**Auteur :** Guy (validation) — Nathalie (rédaction)  
**Version :** v6.0  
**Module :** Dépensier  
**Chemin :** `docs\cahier_de_charge 3.4 depensier\3.4 V6\Note_CDD_3.4.5_Extensions_Depensier_V6.md`

---

## 1️⃣ Catégorisation automatique

### 1.1 Carnet d’équivalences
Création d’un **dictionnaire de correspondances** entre **magasins** et **catégories**.

| Magasin détecté (OCR) | Catégorie automatique     |
|------------------------|---------------------------|
| Bricofonsa             | Sanitaire                 |
| Leroy Merlin           | Bricolage / Outillage     |
| Motrio                 | Garage / Mécanique        |
| Pneu Neuf              | Pneumatique / Entretien   |
| Amazon / AliExpress    | Divers / Fournitures      |
| Carrefour / Alcampo    | Alimentation / Consommable|
| IKEA                   | Mobilier / Décoration     |

➡️ OCR identifie le magasin et **pré-remplit** la catégorie lors de la création de la dépense.  
➡️ L’utilisateur peut **valider ou corriger** manuellement dans la ligne du tableau.

---

## 2️⃣ Lecture ligne à ligne (OCR Document AI)

### 2.1 Analyse du contenu
Lecture **ligne par ligne** dans le justificatif OCR pour reconnaître :
- les **articles** achetés,  
- leurs **quantités**,  
- leurs **prix unitaires**,  
- et leurs **descriptions précises**.
===================Ajout par moi===========================
- la remise sur le prix 30% de remise sur un prix plus cher, 135€ avec remise coute plus cher que le même produit à 99€
Exemples :
```
1x Coude PVC Ø40        1,25 €
1x Coude laiton Ø40     4,90 €
```

➡️ OCR doit distinguer **le matériau** et **le type d’article**,  
car un “Coude 40 PVC” ≠ “Coude 40 Laiton”.

### 2.2 Enregistrement en base
Chaque ligne sera enregistrée dans une **table DepenseLigne** :
| Champ | Exemple |
|--------|----------|
| depense_id | 123 |
| article_nom | Coude PVC Ø40 |
| quantite | 1 |
| prix_unitaire | 1.25 |
| prix_total | 1.25 |
| categorie_auto | Sanitaire |

➡️ Permettra ensuite les comparaisons, les totaux par poste et la garantie par article.

---

## 3️⃣ Achat au meilleur prix

### Objectif
Comparer automatiquement les **prix unitaires** entre différents magasins.

Exemple :
| Article | Bricofonsa | Leroy Merlin | Différence |
|----------|-------------|---------------|-------------|
| Coude PVC Ø40 | 1.25 € | 1.35 € | -7.4 % |
| Té 32 | 1.60 € | 1.49 € | +7.3 % |

### Fonction
- Historiser les prix unitaires dans `DepenseLigne`.  
- L’interface “Comparateur” affichera :
  - le **magasin le plus avantageux**,  
  - le **prix moyen observé**,  
  - et la **tendance** (hausse / baisse).

---

## 4️⃣ Gestion des garanties

### Principe
Lorsqu’un article est reconnu comme **machine, appareil, outil, ou électronique**,  
OCR détecte la mention “Garantie 24 mois”, “2 ans”, etc.

### Données associées à chaque ligne :
| Champ | Exemple |
|--------|----------|
| garantie_mois | 24 |
| garantie_fin | 19/09/2027 |
| type_article | Tronçonneuse électrique |
| statut | En cours / Expirée |

### Interface prévue
- Une **page Garanties** (vue dédiée).  
- Recherche possible : “Où est la facture de la tronçonneuse AL TUNA ?”  
- Si encore sous garantie : badge vert.  
- Si expirée : badge rouge.  
- Si échéance proche : badge orange clair.

---

## 5️⃣ Zébrage du tableau Dépensier

### États et couleurs
| État | Couleur | Description |
|------|----------|-------------|
| **Payée** | Vert clair / vert moyen (zébrage 2 tons) | Ligne confirmée réglée |
| **Non payée (avant échéance)** | Orange clair / orange moyen | Facture en attente mais pas en retard |
| **Non payée (après échéance)** | Rouge fond clair, texte blanc | Retard supérieur à 15 jours |
| **Autres** | Gris clair | Ligne neutre ou brouillon |

### Exemple CSS
```css
.row-paid.is-odd  { background:#eaf9f0; }
.row-paid.is-even { background:#dcf2e6; }

.row-unpaid.is-odd  { background:#fff3e0; }
.row-unpaid.is-even { background:#ffe8cc; }

.row-overdue.is-odd  { background:#ffd2d2; color:white; }
.row-overdue.is-even { background:#ffbfbf; color:white; }
```

---

## 6️⃣ Tuile “Non payées”

### Fonction
- Filtre les dépenses non réglées.  
- Affiche un **badge compteur** du nombre de factures impayées.  
- Permet de **revenir à la liste complète**.

### Exemple visuel
```
🧾 Factures non payées  (3)
⏰ En retard             (1)
↩️ Voir toutes
```

---

## 7️⃣ Gestion des impayés

### 7.1 Zébrage orange (impayées)
- Une ligne sur deux **orange clair**, l’autre **orange plus soutenu**.  
- Maintient la lisibilité du tableau.

### 7.2 Rouge pour dépassement d’échéance
- Dès que la **date d’échéance est dépassée de plus de 15 jours** :
  - fond **rouge clair**,  
  - texte **blanc**,  
  - badge “⚠️ Retard +15j”.

Exemple :
```html
<tr class="row-overdue">⚠️  Retard 18 jours</tr>
```

---

## 8️⃣ Alerte automatique (balance)

- Dès que des factures sont **en retard** ou **au-delà d’un seuil défini** (ex. 500 € d’impayés),
  une **bannière d’avertissement** s’affiche :
  > ⚠️ 5 factures en retard — Total impayé : 742,80 €  
  > Seuil de sécurité dépassé.

- Cette alerte pourra à terme être relayée :
  - sur la **page Compta**,  
  - ou sur le **Tableau de bord principal (TDB Holding)**.

---

## 9️⃣ Structure inchangée (compatibilité)
- Pas de modification de la structure principale du module.  
- Seuls les ajouts sont :
  - `payee`, `date_paiement`, `date_echeance`
  - `garantie_mois`, `garantie_fin` (dans `DepenseLigne`)
  - `categorie_auto` (facultatif)
- Toutes les vues, formulaires et modèles existants restent compatibles.

---

## ✅ Valeurs ajoutées (VA)

| Code | Description |
|-------|--------------|
| VA-01 | Lecture OCR Document AI fiable |
| VA-02 | Catégorisation automatique par magasin |
| VA-03 | Lecture ligne à ligne (articles / prix / garantie) |
| VA-04 | Comparateur de prix entre magasins |
| VA-05 | Suivi des garanties par article |
| VA-06 | Système visuel clair (zébrage multi-états) |
| VA-07 | Gestion complète des paiements et retards |
| VA-08 | Alertes automatiques (retards / seuils) |

---

**Fin de la note — version validée par Guy**
