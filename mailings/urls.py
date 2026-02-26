from django.urls import path
from . import views

app_name = 'mailings'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),  # Главная страница
    path('mailings/', views.MailingListView.as_view(), name='mailing_list'),
    path('mailing/<int:pk>/', views.MailingDetailView.as_view(), name='mailing_detail'),
    path('create/', views.MailingCreateView.as_view(), name='mailing_create'),
    path('<int:pk>/', views.MailingDetailView.as_view(), name='mailing_detail'),
    path('<int:pk>/update/', views.MailingUpdateView.as_view(), name='mailing_update'),
    path('<int:pk>/delete/', views.MailingDeleteView.as_view(), name='mailing_delete'),

    path('<int:pk>/send/', views.SendMailingView.as_view(), name='send_mailing'),

    path('mailing/<int:mailing_id>/attempts/', views.MailingAttemptListView.as_view(), name='attempt_list'),
    path('attempt/<int:pk>/', views.MailingAttemptDetailView.as_view(), name='attempt_detail'),

    path('statistics/', views.StatisticsView.as_view(), name='statistics'),
]
