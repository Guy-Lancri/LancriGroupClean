# ========= ** VIEWS CONTACT ** =========
#                DATE CREE LE 21-09-2025
#                18H00
# ======================================

from django.shortcuts import render

def home(request, societe_slug):
    return render(request, "contacts/home.html", {"societe_slug": societe_slug})




