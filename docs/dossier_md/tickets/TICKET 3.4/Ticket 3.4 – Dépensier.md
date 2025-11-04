# Ticket 3.4 – Dépensier
Date : 24-09-2025

## But
Créer le module Dépensier pour gérer les dépenses quotidiennes liées à une société (catégories, montants, date, justificatifs).

## Fichiers concernés
- C:\Users\Guy\LancriGroup\depensier\models.py
- C:\Users\Guy\LancriGroup\depensier\admin.py
- C:\Users\Guy\LancriGroup\societes\views.py → depensier_home
- C:\Users\Guy\LancriGroup\societes\urls.py
- C:\Users\Guy\LancriGroup\templates\vistia\depensier.html

## Modifications attendues
- Modèle **Depense** (date, catégorie, montant, commentaire, justificatif éventuel).
- Modèle **DepenseCategory** (3 niveaux max de hiérarchie, champ `scope`, slug auto).
- Migration initiale pour les modèles.
- Admin : enregistrer **Depense** et **DepenseCategory** pour gestion depuis `/admin`.
- Vue `depensier_home` reliée au template.
- Tuile Dépensier dans le TDB société → lien fonctionnel.
- Template `depensier.html` : afficher une liste vide de dépenses (fond + escalator/retour).
- Prévoir affichage liste des dépenses + formulaire ajout (placeholder OK au départ).

## Catégories – Brief Architecte

### Rôles & droits
- **AdminCat** : gestion complète des catégories.
- **Utilisateurs** : consultation + choix des catégories.
- **Option GestionCat** : permettre à certains rôles d’ajouter/modifier des catégories depuis le TDB.

### Règles métier
- Hiérarchie max **3 niveaux** (Catégorie → Sous-catégorie → Sous-sous-catégorie).
- Fonctionnalités : **archiver** ou **fusionner** une catégorie.
- Prévoir intégration future de la **TVA par catégorie**.
- Génération automatique d’un **slug unique**.
- Journalisation : toute modification est loggée.

### UX
- Boutons contextuels (« ➕ Ajouter une catégorie », « Archiver », « Fusionner »).
- Recherche filtrante sur les catégories.
- Présentation hiérarchique indentée dans les menus.

### Accessibilité
- Navigation **clavier-first**.
- Compatibilité **screen readers (SR)**.
- Fenêtres de confirmation claires pour actions critiques.

### Flux de proposition
- Possibilité pour les utilisateurs de **proposer une catégorie**.
- Passage en **file d’attente** pour validation par un AdminCat.
- Notification envoyée une fois la catégorie validée ou refusée.

### Critères d’acceptation
- Création, modification et suppression (archivage) d’une catégorie fonctionnent côté TDB.
- Sélection de catégorie obligatoire dans le formulaire Dépense.
- La hiérarchie est respectée (3 niveaux max).
- Les catégories archivées ne sont plus proposées à la saisie.
- Journalisation active.

### Mini-étapes de réalisation
1. Ajouter le modèle **DepenseCategory** avec champ parent (auto-référencé).
2. Migration et enregistrement dans l’admin Django.
3. Adapter le **DepenseForm** pour utiliser les catégories (indentation par profondeur).
4. Créer vue + template pour **ajout de catégorie** depuis le TDB.
5. Ajouter bouton « ➕ Ajouter une catégorie » dans le formulaire Dépense.
6. Implémenter fonctions **archiver/fusionner** (placeholder au début).
7. Tester affichage et sélection d’une catégorie dans le TDB.

## Tests navigation
- Vérifier que la tuile **Dépensier** ouvre bien `/s/vistia/depensier/`.
- Vérifier que la page affiche une **liste vide de dépenses** au départ.
- Vérifier que le modèle Depense apparaît dans `/admin`.
- Vérifier que **Catégorie de dépenses** est bien présent dans `/admin`.
- Vérifier qu’une catégorie ajoutée apparaît dans le formulaire Dépense.

## État
⏳ en cours de développement

## Lien de test
http://127.0.0.1:8000/s/vistia/depensier/
