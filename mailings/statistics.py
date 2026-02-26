from django.db.models import Count, Sum, Q
from .models import Mailing, MailingAttempt

def get_user_statistics(user):
    """Возвращает статистику рассылок для пользователя"""
    # Все рассылки пользователя
    user_mailings = Mailing.objects.filter(user=user)

    # Статистика по попыткам
    attempts_stats = MailingAttempt.objects.filter(
        mailing__in=user_mailings
    ).aggregate(
        total_attempts=Count('id'),
        successful=Count('id', filter=Q(status=MailingAttempt.STATUS_SUCCESS)),
        failed=Count('id', filter=Q(status=MailingAttempt.STATUS_FAILED)),
    )

    # Дополнительная статистика по рассылкам
    mailings_stats = user_mailings.aggregate(
        total_mailings=Count('id'),
        created=Count('id', filter=Q(status=Mailing.STATUS_CREATED)),
        running=Count('id', filter=Q(status=Mailing.STATUS_RUNNING)),
        completed=Count('id', filter=Q(status=Mailing.STATUS_COMPLETED)),
    )

    # Расчёт процента успешности
    total_attempts = attempts_stats['total_attempts'] or 1
    success_rate = (attempts_stats['successful'] / total_attempts) * 100

    return {
        **attempts_stats,
        **mailings_stats,
        'success_rate': round(success_rate, 2),
    }
