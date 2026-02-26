from django.core.mail import send_mail
from django.utils import timezone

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
        try:
            # Отправка письма
            response = send_mail(
                subject=mailing.message.subject,
                message=mailing.message.body,
                from_email='noreply@yourdomain.com',
                recipient_list=[client.email],
                fail_silently=False
            )

            # Запись успешной попытки
            MailingAttempt.objects.create(
                mailing=mailing,
                client=client,
                status=MailingAttempt.STATUS_SUCCESS,
                server_response=f'Письмо отправлено успешно. Код ответа: {response}'
            )
            results['success_count'] += 1
            server_response_text = f'Успешная отправка. Код: {response}'

        except Exception as e:
            # Запись неудачной попытки
            MailingAttempt.objects.create(
                mailing=mailing,
                client=client,
                status=MailingAttempt.STATUS_FAILED,
                server_response=str(e)
            )
            results['failed_count'] += 1
            server_response_text = str(e)

        results['attempts'].append({
            'client_email': client.email,
            'status': 'Успешно' if response else 'Не успешно',
            'server_response': server_response_text
        })

    return results
