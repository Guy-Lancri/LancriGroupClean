# Ticket 3.4 – Dépensier

## Tableau de bord provisoire
- Tuiles visibles dans le TDB Dépensier : **Liste / Ajouter / Documents**  
- TDB Compta : une seule tuile « Dépensier », centrée, fonctionnelle  
- TDB Holding : nettoyé (plus de tuile « Dépensier » parasite)  

---

## Incidents

### 📌 Incident 3.4-A – Accès aux pages `/depensier/liste/` et `/depensier/creer/`
**Constat**  
- Accès direct aux URLs → navigateur affiche **« Ce site est inaccessible »** (pas une erreur Django).  

**Analyse**  
- Vues `DepenseListViewD` et `DepenseCreateViewD` créées.  
- Templates présents.  
- Inclusions probables dans `depensier/urls.py` et `LancriGroup/urls.py`.  
- Problème = serveur/port non lancé.  

**Micro-checklist**  
1. Relancer serveur :  
   ```bash
   py manage.py runserver 127.0.0.1:8000

   Consignes strictes pour Nathalie

Aucune initiative personnelle

Ne modifier que le fichier transmis par Guy

Ne pas corriger seule un bug non demandé

En cas de problème

Stopper immédiatement

Indiquer fichier + ligne concernés

Attendre l’instruction de Bernard avant toute action

Méthode de correction

Guy envoie le fichier précis

Nathalie corrige uniquement le point demandé

Nathalie renvoie le fichier corrigé, sans autre changement

Communication

Réponses brèves (1 phrase max)

Indiquer uniquement le chemin exact du fichier

Ne jamais proposer de solution improvisée
