✅ Oui, tout à fait Guy — excellente réaction.
C’est **Bernard** qui décide du **niveau d’héritage des templates** (global ou module).
Voici la **note formelle à lui transmettre** :

---

# 📩 Note à Bernard — Vérification de l’héritage du template Compta

## Ticket 3.4.6 — Erreur `TemplateDoesNotExist` sur `/s/vistia/compta/`

### 🎯 Problème constaté

Lors de l’accès au TDB Compta, Django renvoie :

```
TemplateDoesNotExist at /s/vistia/compta/
```

Le fichier `home.html` existe pourtant bien sous :

```
C:\Users\Guy\LancriGroup\compta\templates\compta\home.html
```

### 📂 Hypothèse principale

Le problème vient du **template parent non trouvé** :

```django
{% extends "dashboard/base.html" %}
```

➡️ Django ne parvient pas à localiser `dashboard/base.html` selon la configuration actuelle du moteur de templates.

### 🔍 Deux options d’arbitrage

1. **Héritage global (préféré)**
   Bernard valide la présence de :

   ```
   C:\Users\Guy\LancriGroup\templates\base.html
   ```

   Et Nathalie modifie alors la première ligne du fichier en :

   ```django
   {% extends "base.html" %}
   ```

2. **Héritage modulaire (si Bernard le souhaite)**
   On conserve l’héritage du module Dashboard :

   ```django
   {% extends "dashboard/base.html" %}
   ```

   À condition que :

   * `dashboard` soit bien présent dans `INSTALLED_APPS` du `settings.py`
   * le chemin du template soit correct :
     `dashboard/templates/dashboard/base.html`

### ✅ Demande d’arbitrage

> Bernard, peux-tu confirmer si les sous-TDB (Compta, Dépensier, etc.) doivent hériter de `base.html` (global Holding) ou de `dashboard/base.html` (héritage modulaire) ?

Dès ton feu vert, Nathalie adaptera le template `compta/home.html` en conséquence.

---

Souhaites-tu que je la mette directement au format `.md` pour ton dossier `docs\tickets\en_attente` ?
