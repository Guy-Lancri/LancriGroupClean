# 🧩 **Note à Bernard — Validation avant suppression `home.html`**

**Ticket :** 3.4.5 — Harmonisation affichage Dépensier  
**Date :** 27-10-2025 — 04h31  
**Émetteur :** Guy (coordination)  
**Destinataire :** Bernard (architecte)  

---

### 🎯 Objet  
Demande de validation avant renommage ou suppression du fichier critique :  
`C:\Users\Guy\LancriGroup\depensier\templates\depensier\home.html`  

---

### 📌 Contexte  
Le serveur charge toujours l’ancienne page  
(`/s/vistia/depensier/liste/` → HTTP 200 34263).  
Cela indique que la **vue `depensier_liste_simple`** pointe encore sur le **template central** `home.html`.  

Avant toute action (renommage/suppression), validation requise pour :  
1️⃣ Créer un nouveau template dédié : `home_liste.html`  
2️⃣ Ou rediriger définitivement `/liste/` → `/depensier/`  
3️⃣ Ou conserver les deux versions pour test A/B parallèle.  

---

### 🧱 Proposition  
En attente de ton accord, Bernard.  
➡️ **Aucune suppression ni renommage avant validation explicite.**  

---

### 🔍 Effet attendu après validation  
- Le TDB Dépensier charge la **nouvelle page test (`home_liste.html`)** sans casser les routes.  
- L’ancienne `home.html` reste intacte jusqu’à validation finale.  
- Possibilité de **cohabitation temporaire** pour test A/B et retour arrière rapide.  
