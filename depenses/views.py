# ========= ** VUES - DEPENSES ** =========
#              Dernière modif : 26/09/2025 
#              17:25
# =========================================


from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, ListView
from .models import Depense
from .forms import DepenseForm

class DepenseCreateView(LoginRequiredMixin, CreateView):
    model = Depense
    form_class = DepenseForm
    template_name = "depenses/depense_form.html"
    success_url = reverse_lazy("depenses:depense_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["societe"] = getattr(self.request.user, "societe", None)
        return kwargs

class DepenseListView(LoginRequiredMixin, ListView):
    model = Depense
    template_name = "depenses/depense_list.html"
    context_object_name = "depenses"
    paginate_by = 50
