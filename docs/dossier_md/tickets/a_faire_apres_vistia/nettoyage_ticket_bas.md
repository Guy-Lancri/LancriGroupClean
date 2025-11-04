# 🧹 Checklist de Nettoyage des Fichiers Statiques (Images de fond)

## 1. Identifier les fichiers concernés
- [ ] Lister tous les fichiers `fond_*.png`
- [ ] Lister tous les autres fichiers avec `_` dans le nom (images, icônes, etc.)
- [ ] Faire un inventaire complet dans `dashboard/static/dashboard/...`

## 2. Renommer les fichiers
- [ ] Renommer `fond_v1.png` → `fond-v1.png`
- [ ] Renommer `fond_test.png` → `fond-test.png`
- [ ] Renommer tous les fichiers avec `_` en utilisant `-`

⚠️ Conserver la **même casse** (minuscules) pour éviter les soucis sur Linux.

## 3. Rechercher dans le code
- [ ] Scanner les templates Django (`templates/`)
- [ ] Scanner les fichiers CSS (`static/.../*.css`)
- [ ] Scanner le code Python si des chemins statiques sont codés en dur
- [ ] Vérifier les appels `{% static "..." %}`

💡 Commande utile (dans le dossier projet) :
```bash
grep -R "fond_" .

## 4. Tests finaux
- [ ] Lancer le serveur Django (`py manage.py runserver`)
- [ ] Vérifier que toutes les pages affichent bien leurs images de fond
- [ ] Confirmer que plus aucun fichier `_` n’est appelé

