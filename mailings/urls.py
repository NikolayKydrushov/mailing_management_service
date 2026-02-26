from django.urls import path
from . import views

app_name = 'mailings'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),  # Главная
    path('list/', views.MailingListView.as_view(), name='mailing_list'),  # Список рассылок
    path('create/', views.MailingCreateView.as_view(), name='mailing_create'),  # Создание
    path('<int:pk>/', views.MailingDetailView.as_view(), name='mailing_detail'),  # Детали (редирект)
    path('<int:pk>/update/', views.MailingUpdateView.as_view(), name='mailing_update'),  # Редактирование
    path('<int:pk>/delete/', views.MailingDeleteView.as_view(), name='mailing_delete'),  # Удаление
    path('<int:pk>/send/', views.SendMailingView.as_view(), name='send_mailing'),  # Отправка
]
