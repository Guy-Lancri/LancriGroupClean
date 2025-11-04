
========================================================================================================================
ticket 3.4 Synthèse Dépensier V2
Statut: Actif Priorité: Haute Auteur: Guy / Bernard / Nathalie
Date: 15-10-2025
Version: v2.0
Contexte: Refonte complète du module Dépensier (structure, saisie, numérotation interne, intégration bancaire)
Emplacement: C:\Users\Guy\LancriGroup\docs\cahier_de_charge 3.4 depensier\cahier_de_charge 3.4 depensier .md
========================================================================================================================

# 🧾 Synthèse — Nouveau module Dépensier (V2)

## 🔍 Recherche et totaux

* **Icône “Recherche avancée”** → en haut à droite, sur la même ligne que les tuiles.
  → Clic : ouvre un petit panneau déroulant pour filtrer par texte, dates, montants, fournisseurs et statut.
* **Totaux dynamiques** → placés juste au-dessus des colonnes *Montant* et *Magasin*, alignés à droite.
  → Ligne fine sur fond clair affichant :
  *Total du mois en cours · Total par fournisseur sélectionné · (Payés / À payer)*

---
Bandeau-titre fixe

Bandeau centré, couleur or #DAA520, police 1,3× plus grande que les titres de colonnes.

Société → texte : DÉPENSIER – [Nom de la société]

Location / Privé → texte : DÉPENSIER – [Prénom Nom du client]

Le bandeau reste visible en permanence, y compris pendant la saisie ou les filtres.
## 🔹 1. Structure générale

* **Menu latéral gauche** : même couleur que la page de lecture, mais dans une teinte plus foncée pour distinguer la navigation sans casser l’harmonie visuelle.
* **Tuiles principales (en haut de la feuille)** :

  1. ➕ Ajouter une dépense
  2. 🏢 Ajouter un magasin / fournisseur
  3. 📊 Planning de Gantt — suivi des dépenses dans le temps (entretien, loyers, chantiers, etc.)
  4. 📈 Graphiques — totaux, comparaisons et répartitions (catégories, mois, fournisseurs).
* **Icônes fixes en bas à gauche** :
  🚗 Escalator → retour vers le TDB Holding (LancriGroup)
  🧱 Escalier → retour vers le TDB Société parent
  (Position et taille identiques aux autres modules pour une cohérence visuelle.)

---

## ➕ Ajouter une dépense

* Clic → zone de saisie encadrée de deux lignes pointillées rouges : une au-dessus, une au-dessous et entre chaque colonne, pour bien délimiter la nouvelle dépense.
* Champs visibles : date, montant, magasin, etc.
* Texte **“AJOUT D’UNE DÉPENSE”** en haut à gauche, deux lignes au-dessus de la colonne “Date”, en rouge et en gras pendant la saisie.
* Police rouge jusqu’à validation.
* Deux icônes à droite : ✅ (enregistrer) et ❌ (annuler).
* Une fois validée, la ligne repasse en noir et le titre disparaît.

---

## 🏢 Ajout d’un fournisseur / magasin

### Contexte automatique

* Dépensier Société → bouton : **“Ajouter un fournisseur”**.
* Dépensier Location / Privé → bouton : **“Ajouter un magasin”**.
  (Pas de double-choix : le libellé s’adapte au contexte.)

### Comportement commun

* Clic → une zone de saisie encadrée par deux lignes pointillées rouges apparaît **deux lignes sous le tableau des dépenses**, dans la même page, sans ouvrir d’autre écran.
* Bandeau rouge et gras en haut à gauche : “AJOUT D’UN FOURNISSEUR” ou “AJOUT D’UN MAGASIN”.
* Saisie rouge jusqu’à validation : ✅ valider / ❌ annuler.
* Après validation, la zone disparaît, seul le nom reste visible dans la liste.
* Double-clic sur le nom → ouvre la fiche complète (consultation / mise à jour).
* Accès également via le menu “Personnes / Magasins” pour gestion complète.

---

### Cas A — Dépensier Société → Fournisseur

* Ordre des champs (obligatoire) :

  1. N° TVA / BCE (ou équivalent) → clé d’identification et auto-remplissage.
  2. Nom
  3. Localité
  4. Pays
  5. Téléphone
  6. Email
  7. Notes internes
* Vérifications automatiques à la saisie du numéro :

  * UE : VIES + registre national (BCE BE, INSEE/SIREN FR, AEAT ES, KvK NL, etc.)
  * Hors UE : registre national équivalent.
* Champs de conformité :

  * TVA vérifiée (case + date + “par qui”)
  * Attestations fiscales / sociales (PDF)
  * Résultat (OK / À risque + note)
  * Prochaine vérif (date) avec rappel automatique
* Règle chantier : à chaque nouveau chantier, re-vérification obligatoire de tous les sous-traitants avant paiement.

---

### Cas B — Dépensier Location / Privé → Magasin

* Champs simplifiés (3×3 ou 4×3 lignes) :
  Nom, Localité, Pays, Téléphone, Email (TVA non requise).
* Aucune vérification administrative : fiche orientée contact et usage pratique.
* Même logique ✅ / ❌ et double-clic pour consultation.

---

## Documents et encodage

* **Sources possibles (sociétés)** : OCR · mail · GSM (photo / WhatsApp) · scanner · manuel · dossier surveillé par société.
* **Sources possibles (location / privé)** : OCR · mail · GSM (photo / WhatsApp) · scanner · manuel.
* Identification automatique du fournisseur / magasin ; si inconnu → fiche provisoire rouge, à valider.

---

## 🔹 2. Présentation de la liste

* Tableau avec 4 à 5 colonnes essentielles :
  *Date | Montant | Magasin/Fournisseur | Statut | Justificatif*
* Autres informations (catégorie, garantie, document, notes, etc.) → via double-clic.
* Montants supérieurs au seuil défini (par défaut 500 €, modifiable dans la fiche société ou la fiche client) → affichés en rouge et/ou gras.
* Filtres rapides : texte, statut (tous / payés / à payer), période ou année.

---

## 🔹 3. Fichiers et documents

* Tous les documents affichés en français.
* Originaux conservés séparément, par année et par société :
  `/Documents/2025/originaux/`, `/Documents/2025/traduits/`.
* Archivage automatique chaque fin mars de l’année suivante.

---

## 🔹 4. Conservation et archivage

| Type de dépensier        | Durée  | Dossier                  |
| ------------------------ | ------ | ------------------------ |
| Général (sociétés)       | 5 ans  | /Documents/<année>/      |
| Chantiers (construction) | 10 ans | Dossier chantier complet |

---

## 🔹 5. Recherche

* Par défaut : année active.
* Filtre multi-années possible (ex. 2023–2025).
* Recherche décennale réservée aux dépensiers de chantiers.

---

## 🔹 6. Relation avec la banque

1. **Une seule filière d’import**
   → tout passe par le même pipeline “Relevés bancaires” → format canonique unique.
2. **Déduplication automatique**
   → empreinte par mouvement (hash de date+montant+IBAN/compte+référence).
   → si un mouvement existe déjà → ignoré.
3. **Priorité des sources**
   → API (PSD2) > Fichier CSV/XML > Mail > GSM.
   → si doublon, on garde la plus fiable selon cet ordre.
4. **Marqueur de provenance**
   → chaque ligne stocke la source (API/CSV/Mail/GSM), l’horodatage et le fichier d’origine.
5. **Fenêtre anti-doublons**
   → tolérance ±2 jours sur la date valeur pour éviter les doublons inter-banques/jours fériés.
6. **Statuts clairs**
   → Importé → Lettré (rapproché avec une dépense) → Anomalie (paiement sans facture / facture sans paiement).
   → file “À vérifier” pour les cas ambigus.
7. **Règles de lettrage (rapprochement)**
   → Montant égal ± tolérance, date proche, même fournisseur/IBAN, référence prioritaire.
8. **Journal & traçabilité**
   → historique complet (qui, quand, quoi) et possibilité de rejouer un import sans doublons.

---

## 🔹 Justificatif interne — Numérotation et traçabilité

La **numérotation interne** agit comme un **compteur d’activité**.
Elle est générée automatiquement à chaque nouvelle dépense et ne peut pas être modifiée manuellement.

Elle permet :

* de **compter les achats** par mois, année, société, chantier ou maison ;
* de **retrouver rapidement** une dépense sans dépendre du numéro du fournisseur ;
* de **lier facilement** les documents associés (factures → dossier factures ; tickets → dossier tickets) ;
* et de **suivre la chronologie complète** des opérations.

Le champ **“Justificatif interne”** ne remplace ni la facture ni le ticket, mais sert de **référence unique** pour la traçabilité.

Il autorise en plus des **recherches et statistiques automatiques** :

* nombre total de justificatifs par période (mois, année, société) ;
* nombre par fournisseur (croisement avec le champ “Fournisseur”) ;
* répartition par type (factures vs tickets) ;
* analyse par chantier ou maison si la dépense y est rattachée.

🔘 Un seul champ bien géré suffit à garantir **traçabilité, statistiques et contrôle chronologique**.

---

🔘 **Version validée — Base de développement Nathalie (Ticket 3.4.6 → V2 finalisée)**
