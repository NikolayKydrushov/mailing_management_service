from django.core.mail import send_mail
from django.utils import timezone

from config import settings
from users.models import ROLE_MANAGER
from .models import Mailing, MailingAttempt

def send_mailing_manually(mailing_id, user):
    try:
        mailing = Mailing.objects.get(id=mailing_id)
    except Mailing.DoesNotExist:
        return {'success': False, 'error': 'Рассылка не найдена'}

    # Проверка прав доступа
    if mailing.user != user and user.role != ROLE_MANAGER:
        return {
            'success': False,
            'error': 'У вас нет прав для отправки этой рассылки'
        }

    now = timezone.now()
    if not (mailing.start_time <= now <= mailing.end_time):
        return {
            'success': False,
            'error': f'Рассылка может быть отправлена только с {mailing.start_time} до {mailing.end_time}'
        }

    recipients = mailing.recipients.all()
    results = {
        'success_count': 0,
        'failed_count': 0,
        'total': recipients.count(),
        'attempts': []
    }

    for client in recipients:
        # Определяем статус и ответ ДО создания объекта
        status = MailingAttempt.STATUS_FAILED
        server_response = ''

        try:
            # Отправка письма
            sent_count = send_mail(
                subject=mailing.message.subject,
                message=mailing.message.body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[client.email],
                fail_silently=False
            )

            if sent_count == 1:
                status = MailingAttempt.STATUS_SUCCESS
                server_response = 'Письмо отправлено успешно'
            else:
                server_response = 'Письмо не было отправлено (неизвестная ошибка)'

        except Exception as e:
            server_response = str(e)

        # Создаем запись о попытке
        MailingAttempt.objects.create(
            mailing=mailing,
            client=client,
            status=status,
            server_response=server_response
        )

        # Обновляем счетчики
        if status == MailingAttempt.STATUS_SUCCESS:
            results['success_count'] += 1
        else:
            results['failed_count'] += 1

        results['attempts'].append({
            'client_email': client.email,
            'status': status,
            'server_response': server_response
        })

    return results
