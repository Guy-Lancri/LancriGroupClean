# 📩 Bernard → Nathalie — Ticket 3.4.3 Dépensier · Extension “Magasin & OCR”

## 1) Constat
* Le modèle **Depense** contient actuellement : `date`, `montant`, `category`, `commentaire`.  
* Cela suffit pour du suivi global, mais ne permet pas une analyse fine par **enseigne** ni par **produit**.  
* Avec l’arrivée de la **lecture OCR des tickets de caisse**, davantage d’informations seront disponibles (enseigne, SIRET, lignes articles, TVA, etc.).  

## 2) Décision court terme
* Ajouter dès maintenant dans `Depense` un champ **`magasin`** (`CharField`, max_length=100).  
* Champ saisi manuellement, ou rempli automatiquement plus tard via OCR.  
* Adapter formulaire + liste pour inclure ce champ.  
* Permettre totaux par magasin (comparaison Aldi vs Carrefour).  

## 3) Décision moyen terme (OCR-ready)
* Créer modèle **DepenseLigne** lié à Depense :  
  - `libelle` (produit), `quantite`, `pu_ttc`, `montant_ttc`, `tva_tx`, `ean` (optionnel).  
* Associer chaque dépense à un justificatif (image/pdf ticket).  
* Stocker texte OCR + JSON parsé.  
* Empreinte (hash) pour éviter doublons (même ticket importé deux fois).  

## 4) Alignement futur
* Préparer connexion bancaire (PSD2).  
* Objectif : rapprochement “opération CB ↔ ticket” par date/montant/enseigne.  
* Résultat : flux automatisé mais contrôlable → “dépense validée par ticket associé”.  
