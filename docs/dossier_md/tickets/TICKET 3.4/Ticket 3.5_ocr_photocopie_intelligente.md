# Ticket 3.5 – OCR & Photocopie intelligente

## 🎯 Objectif
Mettre en place une fonction OCR avancée permettant :
- l’extraction du texte (FR, ES, EN),
- la reconstitution fidèle de la mise en page originale (logos, cachets, colonnes, tampons),
- la traduction automatique (FR ↔ ES ↔ EN),
- l’export final en PDF/Word ressemblant à l’original,
- l’ajout systématique d’une **mention légale** sur chaque page traduite.

---

## 🔑 Points clés
1. **OCR classique**  
   - Texte brut, rapide mais sans mise en page.  

2. **OCR avancé (photocopie intelligente)**  
   - Analyse des zones de texte et reconstitution du document :  
     - titres, tableaux, colonnes, logos, tampons, signatures.  
   - Génération d’un PDF/Word proche de l’original.  

3. **Traduction**  
   - Texte traduit replacé dans la même structure.  
   - Ajustement automatique si le texte est plus long (FR > ES > EN).  
   - Conservation du visuel global.  
   - ❌ Logos, tampons et signatures **ne sont jamais traduits** (rappel règle A.7-S4 CDC).  

4. **Mention légale obligatoire**  
   - Ajoutée en **bas de chaque page**.  
   - Texte :  
     ```
     ⚠ Ceci est une traduction transmise à titre d’information. L’original prévaut en cas de divergence.
     ```  
   - Style :  
     - Rouge si le document est en noir & blanc.  
     - Blanc sur fond rouge si le document est en couleur.  
   - Taille police : petite mais lisible (ex. Arial 10).  

---

## 📖 Exemple d’usage
- Facture espagnole scannée.  
- Résultats attendus :  
  - Original archivé (image/photo).  
  - Version traduite en français (photocopie intelligente).  
  - Mention légale ajoutée automatiquement dans le footer (rouge/blanc).  

---

## 📂 Chemin du fichier
À enregistrer sous :  

# Ticket 3.5 – OCR & Photocopie intelligente

## Objectif
Mettre en place une fonction OCR avancée permettant :  
- Extraction texte (FR, ES, EN)  
- Reconstitution fidèle de la mise en page originale (logos, colonnes, tampons, cachets)  
- Traduction automatique (FR ↔ ES ↔ EN)  
- Export final en PDF/Word ressemblant à l’original  
- Mention légale obligatoire en bas de chaque page traduite :  
  ⚠ Ceci est une traduction transmise à titre d’information. L’original prévaut en cas de litige.

---

## Incidents

### (placeholder) 📌 Incident 3.5-A – à compléter
*(sera rempli lors du premier problème rencontré)*  

---

# Consignes strictes pour Nathalie
1. **Aucune initiative personnelle**  
   - Ne jamais modifier un autre fichier que celui transmis par Guy  
   - Ne pas coder ou corriger au hasard  

2. **En cas de problème**  
   - Stopper immédiatement  
   - Indiquer le fichier + la ligne concernés  
   - Attendre l’instruction de Bernard avant toute action  

3. **Méthode de correction**  
   - Guy t’envoie le fichier précis  
   - Tu corriges uniquement le point demandé  
   - Tu renvoies le fichier corrigé, sans autre modification  

4. **Communication**  
   - Réponses **brèves** (1 phrase max)  
   - Donner uniquement le **chemin exact du fichier**  
   - Ne jamais proposer de solution improvisée  

👉 Objectif : garder le Ticket 3.5 sous contrôle strict, avec suivi des incidents comme pour le 3.4.

