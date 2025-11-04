3.4.8 — Suivi budgétaire (LGJA) — Note interne architecte

💡 Statut : réservé (non communiqué à Nathalie)
Ce volet sera activé après stabilisation complète du module Dépensier (3.4.5).

🎯 Objectif

Permettre le suivi du budget global d’une société (ex. LGJA) :

visualiser le budget initial,

cumuler automatiquement les dépenses réalisées,

afficher le solde restant.

🧱 Exemple de simulation

Budget initial : 250 000 €
Dépenses :

Leasing machine : 1 250 €

Isoblocs : 40 000 €

Total dépenses : 41 250 €
Solde restant : 208 750 €

🧩 Structure envisagée

Table BudgetGlobal (societe, année, montant_initial).

Calcul automatique du solde : montant_initial - somme(dépenses).

Affichage dans le TDB Dépensier :

Tuile “Budget global” → (Budget, Total dépenses, Solde).

Tuile “Détail des dépenses” → liste des lignes récentes.

🕓 Phase

À conserver comme préparation architecturale, non prioritaire à ce stade.