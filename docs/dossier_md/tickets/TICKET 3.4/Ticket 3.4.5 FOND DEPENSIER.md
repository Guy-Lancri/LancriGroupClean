# ====================================================
#   Projet      : LancriGroup
#   Module      : Dashboard / Thèmes
#   Fichier     : 3.4.5_fond_depensier_test.md
#   Auteur      : Guy
#   Ticket      : 3.4.5 / Fond Dépensier (THEME)
#   Version     : v1.0
#   Créé le     : 01-10-2025 20:00 (Europe/Paris)
#   Dernière modif : 01-10-2025 20:00 (Europe/Paris)
#   Description : Plan de test pour l’affichage du fond spécifique “Dépensier”
# ====================================================

## 🎯 Objectif
Vérifier que le TDB Dépensier affiche **exclusivement** son fond dédié via le THEME (pas de chemin en dur), en **dev** et **prod**.

---

## 📁 Fichiers & chemins
- THEME JSON (DB) : champ `Societe.theme_json`
- Image fond : `dashboard/background/vistia/fond_depensier/fond_depensier.png`
  - Disque : `C:\Users\Guy\LancriGroup\dashboard\static\dashboard\background\vistia\fond_depensier\fond_depensier.png`
- Base template : `C:\Users\Guy\LancriGroup\dashboard\templates\dashboard\base.html`
  - Ligne `<body>` attendue :
    ```html
    <body style="background-image:url('{% static THEME.background %}');">
    ```

---

## ✅ Pré-conditions
- [ ] L’image `fond_depensier.png` existe au chemin statique indiqué.
- [ ] `Societe.theme_json` contient :
  ```json
  {
    "background": "dashboard/background/vistia/fond_depensier/fond_depensier.png"
  }
