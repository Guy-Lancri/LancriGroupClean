Ticket 0 – Récapitulatif initial

Date : 24-09-2025

A.11 – Structure TDB Société

But : définir la structure de base réutilisable par toutes les sociétés (fond, logo, escalator, 5 tuiles fixes).

Fichiers :

C:\Users\Guy\LancriGroup\societes\models.py

C:\Users\Guy\LancriGroup\societes\views.py

C:\Users\Guy\LancriGroup\societes\urls.py

C:\Users\Guy\LancriGroup\templates\societes\base_societe.html

Modifications :

Modèle Societe (slug, thème, logo).

Routage générique /s/<societe_slug>/.

Context processor pour thème/logo.

État : ✅ validé

Lien de test : http://127.0.0.1:8000/s/vistia/

A.12 – TDB Vistia

But : créer le tableau de bord Vistia avec son identité visuelle (violet/or, fond, logo, escalator).

Fichiers :

C:\Users\Guy\LancriGroup\templates\vistia\home.html

C:\Users\Guy\LancriGroup\dashboard\static\dashboard\background\vistia\fond.png

Modifications :

Mise en page des tuiles Vistia.

Ajout escalator retour vers Holding.

État : ✅ validé

Lien de test : http://127.0.0.1:8000/s/vistia/

A.13 – Ticket 3 : Modules Vistia

But : intégrer les premiers modules métiers partagés dans le TDB Vistia.

Fichiers :

C:\Users\Guy\LancriGroup\societes\views.py

C:\Users\Guy\LancriGroup\societes\urls.py

C:\Users\Guy\LancriGroup\templates\vistia\home.html

Modifications :

Création des vues placeholders pour Modules, Clients, Documents, Pub, Compta.

Connexion avec les tuiles correspondantes.

État : ✅ validé

Lien de test : http://127.0.0.1:8000/s/vistia/

3.0 – Socle multi-sociétés

But : mettre en place un socle générique avec routage, thème et logo par société.

Fichiers :

C:\Users\Guy\LancriGroup\LancriGroup\urls.py

C:\Users\Guy\LancriGroup\societes\urls.py

Modifications :

Inclusion dynamique avec namespace vistia.

Routes génériques par slug société.

État : ✅ validé

Lien de test : http://127.0.0.1:8000/s/vistia/

3.1 – Contacts

But : module de saisie pour clients, fournisseurs, autonomos.

Fichiers :

C:\Users\Guy\LancriGroup\societes\views.py → saisie_personnes_home

C:\Users\Guy\LancriGroup\templates\vistia\clients.html

Modifications :

Vue reliée à un template avec fond et escalator.

État : ✅ validé

Lien de test : http://127.0.0.1:8000/s/vistia/clients/

3.2 – Documents

But : gérer contrats et documents liés aux sociétés.

Fichiers :

C:\Users\Guy\LancriGroup\societes\views.py → documents_home

C:\Users\Guy\LancriGroup\templates\documents\home.html

Modifications :

Vue reliée à un template avec fond et escalator.

État : ✅ validé

Lien de test : http://127.0.0.1:8000/s/vistia/documents/

3.3 – Compta

But : créer le module comptabilité (factures, paiements).

Fichiers :

C:\Users\Guy\LancriGroup\compta\models.py

C:\Users\Guy\LancriGroup\societes\views.py → compta_home

C:\Users\Guy\LancriGroup\templates\vistia\compta.html (placeholder à créer/compléter)

Modifications :

Ajout modèles Facture/Paiement.

Migration appliquée (0001_initial).

Tuile Compta reliée au template.

État : ⏳ en cours (admin + affichage liste factures à faire)

Lien de test : http://127.0.0.1:8000/s/vistia/compta/