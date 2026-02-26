from django.shortcuts import render
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Client
from .forms import ClientForm

from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
from django.core.cache import cache

# Create your views here.

@method_decorator(cache_page(60 * 5), name='dispatch')
class ClientListView(ListView):
    model = Client
    template_name = 'clients/client_list.html'
    context_object_name = 'clients'
    paginate_by = 10

    def get_queryset(self):
        # Кешируем только для неавторизованных или общий список
        cache_key = f'clients_list_page_{self.request.GET.get("page", 1)}'
        cached_queryset = cache.get(cache_key)

        if cached_queryset:
            return cached_queryset

        queryset = super().get_queryset()
        cache.set(cache_key, queryset, 300)
        return queryset

class ClientDetailView(DetailView):
    model = Client
    template_name = 'clients/client_detail.html'

class ClientCreateView(CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'clients/client_form.html'
    success_url = reverse_lazy('clients:client_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        # Сбрасываем кеш главной страницы (там количество получателей)
        cache.delete('dashboard_statistics')
        # Сбрасываем кеш списка клиентов
        cache.delete_pattern('clients_list_*')
        return response

class ClientUpdateView(UpdateView):
    model = Client
    form_class = ClientForm
    template_name = 'clients/client_form.html'
    success_url = reverse_lazy('clients:client_list')

class ClientDeleteView(DeleteView):
    model = Client
    template_name = 'clients/client_confirm_delete.html'
    success_url = reverse_lazy('clients:client_list')
