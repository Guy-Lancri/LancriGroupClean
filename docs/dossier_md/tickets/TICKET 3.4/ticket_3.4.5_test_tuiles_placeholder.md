# Ticket 3.4.5 – TDB LancriGroup  
## Test d’accessibilité des tuiles — Mode “Site en construction”  
Date : 08-10-2025  
Auteur : Bernard  

---

## 🎯 Objectif
Mettre en place un test simple pour vérifier que **toutes les tuiles du TDB LancriGroup** sont bien connectées avant de figer la version stable.

---

## 🧩 Tâche à réaliser (Nathalie)

### 1. Créer un template commun “en construction”
**Chemin :**  
`C:\Users\Guy\LancriGroup\templates\dashboard\placeholder.html`
```html
<!-- ========= PLACEHOLDER MODULE ========= -->
{% extends "base.html" %}
{% block title %}Module en construction{% endblock %}
{% block content %}
<div style="text-align:center;padding:4rem 1rem;">
  <h1>🚧 Module en construction</h1>
  <p>Cette tuile est bien connectée mais le module n’est pas encore actif.</p>
  <a href="{% url 'dashboard:home' %}">↩︎ Retour au tableau de bord</a>
</div>
{% endblock %}
