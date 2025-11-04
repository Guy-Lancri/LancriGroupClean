# Ticket 3.3 – Compta
Date : 24-09-2025

## But
Créer le module Compta (factures, paiements, affichage liste).

## Fichiers concernés
- C:\Users\Guy\LancriGroup\compta\models.py
- C:\Users\Guy\LancriGroup\compta\admin.py
- C:\Users\Guy\LancriGroup\societes\views.py → compta_home
- C:\Users\Guy\LancriGroup\societes\urls.py
- C:\Users\Guy\LancriGroup\templates\vistia\compta.html

## Modifications attendues
- Modèles **Facture** et **Paiement** (avec migrations).
- Admin : enregistrer Facture et Paiement pour gestion depuis `/admin`.
- Vue `compta_home` reliée au template.
- Tuile Compta dans le TDB société → lien fonctionnel.
- Template `compta.html` : afficher une liste vide de factures (fond + escalator/retour).
- Prévoir affichage liste factures et paiements (placeholder OK au départ).
- Migration appliquée (0001_initial).

## Tests navigation
- Vérifier que la tuile **Compta** ouvre bien `/s/vistia/compta/`.
- Vérifier que la page affiche une **liste vide de factures** (pas seulement un texte fixe).
- Vérifier que les modèles Facture et Paiement apparaissent bien dans `/admin`.

## État
⏳ en cours (admin + affichage liste factures à finaliser)

## Lien de test
http://127.0.0.1:8000/s/vistia/compta/
