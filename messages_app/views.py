from django.shortcuts import render

from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
from .models import Message
from .forms import MessageForm

# Create your views here.

@method_decorator(cache_page(60 * 5), name='dispatch')
class MessageListView(ListView):
    model = Message
    template_name = 'messages/message_list.html'
    context_object_name = 'messages'
    paginate_by = 10

class MessageDetailView(DetailView):
    model = Message
    template_name = 'messages/message_detail.html'

class MessageCreateView(CreateView):
    model = Message
    form_class = MessageForm
    template_name = 'messages/message_form.html'
    success_url = reverse_lazy('messages:message_list')

class MessageUpdateView(UpdateView):
    model = Message
    form_class = MessageForm
    template_name = 'messages/message_form.html'
    success_url = reverse_lazy('messages:message_list')

class MessageDeleteView(DeleteView):
    model = Message
    template_name = 'messages/message_confirm_delete.html'
    success_url = reverse_lazy('messages:message_list')
