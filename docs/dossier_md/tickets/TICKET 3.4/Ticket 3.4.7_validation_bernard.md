# ====================================================
#   Projet      : LancriGroup
#   Module      : Dashboard (Base)
#   Fichier     : docs/tickets/validations/3.4.7_validation_bernard.md
#   Auteur      : Bernard
#   Ticket      : 3.4.7 / Parade & Passage (icônes manquants)
#   Version     : v1.0
#   Créé le     : 11-10-2025 09H55 (Europe/Paris)
#   Dernière modif : 11-10-2025 09H55 (Europe/Paris)
#   Description : Validation officielle Bernard — Intégration de la bannière d’avertissement (DEBUG_VISUEL)
# ====================================================

📩 **Note à Nathalie — Validation Bernard (Ticket 3.4.7)**  

**Objet :** Intégration validée — Gestion des icônes manquants (“Parade & Passage”)  
**Date :** 11-10-2025  
**Validé par :** Bernard  
**Rédacteurs initiaux :** Guy & Nathalie  

---

### ✅ **Décision**

Bernard valide intégralement la proposition du Ticket 3.4.7.  
Tu peux intégrer sans attendre les éléments suivants :

- **dashboard/base.html** → ajout du bandeau conditionnel  
- **settings.py** → variable `DEBUG_VISUEL = True`  
- **balises `<img>` concernées** → ajout de `onerror`  

---

### 🧭 **Rappel méthode “Parade & Passage”**

- Si la bannière s’affiche :  
  → noter “⚠️ Icônes manquants détectés — détail visuel, non bloquant.”  
- **Guy** poursuit la validation fonctionnelle.  
- **Bernard** crée un sous-ticket correctif (ex. *3.4.7a*) si nécessaire.  

---

### 🧱 **Effet attendu**

- Aucun blocage lors d’un oubli d’icône.  
- Signal clair pour repérage visuel.  
- Travail fluide, production continue.  

---

> ✳️ *Fin de note — Ticket 3.4.7 validé pour intégration Nathalie (version v1.0).*
