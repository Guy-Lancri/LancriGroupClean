{# ====================================================
   Projet      : LancriGroup
   Module      : Depensier
   Fichier     : templates/depensier/partials/_depense_row.html
   Auteur      : Nathalie (pour Guy)
   Ticket      : 3.4.3_V3-A — Inline Dépense (ajout dynamique)
   Version     : v1.1
   Créé le     : 18-10-2025 (Europe/Madrid)
   Dernière modif : 19-10-2025 🕓 08h20 (Europe/Madrid)
   Description : Ligne du tableau (uniquement <tr>…</tr>)
   Note        : 5 colonnes = Date | Montant | Catégorie | Magasin | Justificatif
=================================================== #}

<tr id="depense-{{ d.id }}">
  <td style="text-align:center;">{{ d.date|date:"d/m/Y" }}</td>
  <td style="text-align:right;">{{ d.montant_total|floatformat:2 }}</td>

  <td>
    {% if d.categorie %}
      {{ d.categorie.nom }}
    {% else %}
      <span style="color:#999;">—</span>
    {% endif %}
  </td>

  <td>
    {% if d.magasin %}
      {{ d.magasin.nom }}
      {% if d.magasin.adresse %}
        <br><small style="color:#777;">{{ d.magasin.adresse }}</small>
      {% endif %}
    {% else %}
      <span style="color:#999;">—</span>
    {% endif %}
  </td>

  {# Colonne justificatif : simple placeholder pour v1.8 (pas de lien obligatoire) #}
  <td>
    <span style="color:#999;">—</span>
  </td>
</tr>
