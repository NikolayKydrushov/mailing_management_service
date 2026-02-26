from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect
from django.views.decorators.cache import cache_page
from django.views.generic import View, ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.utils import timezone, cache
from django.urls import reverse_lazy
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator

from users.models import ROLE_USER, ROLE_MANAGER
from .services import send_mailing_manually
from .models import Mailing, MailingAttempt, Client
from .forms import MailingForm
from .statistics import get_user_statistics

from .permissions import UserAccessMixin

# Create your views here.

@method_decorator(cache_page(60 * 2), name='dispatch')  # 2 минуты для рассылок
class MailingListView(UserAccessMixin, ListView):
    model = Mailing
    template_name = 'mailings/mailing_list.html'
    context_object_name = 'mailings'
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == ROLE_USER:
            qs = qs.filter(user=self.request.user)

        # Добавляем prefetch_related для оптимизации
        return qs.select_related('user', 'message').prefetch_related('recipients', 'attempts')

class MailingDetailView(UserAccessMixin, DetailView):
    model = Mailing
    template_name = 'mailings/mailing_detail.html'  # Оставим для обратной совместимости

    def get(self, request, *args, **kwargs):
        # Вместо отдельной страницы - показываем сообщение и редирект на список
        from django.contrib import messages
        mailing = self.get_object()
        messages.info(request, f'Рассылка: {mailing}')
        return redirect('mailings:mailing_list')

class MailingCreateView(LoginRequiredMixin, CreateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailings/mailing_form.html'
    success_url = reverse_lazy('mailings:mailing_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)

        # Сбрасываем кеш статистики для этого пользователя
        cache.delete(f'user_stats_{self.request.user.id}')
        # Сбрасываем кеш главной страницы
        cache.delete('dashboard_statistics')

        return response

class MailingUpdateView(UserAccessMixin, UpdateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailings/mailing_form.html'
    success_url = reverse_lazy('mailings:mailing_list')

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
        # Менеджеры могут только отключать рассылки
        if (request.user.role == ROLE_MANAGER and
            'is_active' in request.POST):
            mailing = self.get_object()
            mailing.is_active = request.POST.get('is_active') == 'on'
            mailing.save()
            return redirect(self.success_url)
        return response

    def form_valid(self, form):
        response = super().form_valid(form)

        # Сбрасываем кеш статистики для этого пользователя
        cache.delete(f'user_stats_{self.request.user.id}')
        cache.delete('dashboard_statistics')

        return response

class MailingDeleteView(UserAccessMixin, DeleteView):
    model = Mailing
    template_name = 'mailings/mailing_confirm_delete.html'
    success_url = reverse_lazy('mailings:mailing_list')

    def delete(self, request, *args, **kwargs):
        if request.user.role == ROLE_MANAGER:
            raise PermissionDenied("Менеджеры не могут удалять рассылки")
        return super().delete(request, *args, **kwargs)

class SendMailingView(View):
    def post(self, request, pk):
        try:
            mailing = Mailing.objects.get(id=pk)
            # Проверка прав доступа
            if (mailing.user != request.user and
                request.user.role != ROLE_MANAGER):
                return JsonResponse({
                    'success': False,
                    'message': 'У вас нет прав для отправки этой рассылки'
                }, status=403)
        except Mailing.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Рассылка не найдена'
            }, status=404)

        result = send_mailing_manually(pk)

        if result.get('success') is False:
            return JsonResponse({
                'success': False,
                'message': result['error']
            }, status=400)

        return JsonResponse({
            'success': True,
            'message': f'Отправка завершена: {result["success_count"]} успешно, {result["failed_count"]} ошибок',
            'details': result
        })


@method_decorator(cache_page(60 * 5), name='dispatch')  # Кешировать всю страницу на 5 минут
class DashboardView(TemplateView):
    template_name = 'mailings/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()

        # Пробуем получить данные из кеша
        cache_key = 'dashboard_statistics'
        stats = cache.get(cache_key)

        if not stats:
            # Если в кеше нет - вычисляем
            stats = {
                'total_mailings': Mailing.objects.count(),
                'active_mailings': Mailing.objects.filter(
                    start_time__lte=now,
                    end_time__gte=now
                ).count(),
                'unique_recipients': Client.objects.count(),
            }
            # Сохраняем в кеш на 5 минут
            cache.set(cache_key, stats, 300)

        context.update(stats)

        # Статистика пользователя (не кешируем, так depends on user)
        if self.request.user.is_authenticated:
            from .statistics import get_user_statistics
            context['user_stats'] = get_user_statistics(self.request.user)
            context['recent_attempts'] = MailingAttempt.objects.filter(
                mailing__user=self.request.user
            ).select_related('client', 'mailing')[:5]

        return context


@method_decorator(login_required, name='dispatch')
class StatisticsView(TemplateView):
    template_name = 'mailings/statistics.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_stats = get_user_statistics(self.request.user)
        context['stats'] = user_stats
        return context
