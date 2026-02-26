from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from messages_app.models import Message
from clients.models import Client

# Create your models here.

class Mailing(models.Model):
    STATUS_CREATED = 'Создана'
    STATUS_RUNNING = 'Запущена'
    STATUS_COMPLETED = 'Завершена'

    STATUS_CHOICES = [
        (STATUS_CREATED, 'Создана'),
        (STATUS_RUNNING, 'Запущена'),
        (STATUS_COMPLETED, 'Завершена'),
    ]

    user = models.ForeignKey(
        'users.CustomUser',
        on_delete=models.CASCADE,
        verbose_name='Пользователь',
        help_text='Кто создал рассылку',
        null=True,
        blank=True
    )
    start_time = models.DateTimeField(
        verbose_name='Дата и время начала',
        help_text='Когда рассылка может быть запущена'
    )
    end_time = models.DateTimeField(
        verbose_name='Дата и время окончания',
        help_text='До какого момента разрешено выполнять отправку'
    )
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        verbose_name='Сообщение',
        help_text='Письмо, которое будет отправлено'
    )
    recipients = models.ManyToManyField(
        Client,
        verbose_name='Получатели',
        help_text='Список клиентов для рассылки'
    )

    class Meta:
        verbose_name = 'Рассылка'
        verbose_name_plural = 'Рассылки'
        ordering = ['-start_time']

    def clean(self):
        """Валидация дат"""
        now = timezone.now()

        if self.start_time < now:
            raise ValidationError('Дата начала не может быть в прошлом.')

        if self.end_time <= self.start_time:
            raise ValidationError('Дата окончания должна быть позже даты начала.')

    @property
    def status(self):
        """Динамическое вычисление статуса"""
        now = timezone.now()

        if now < self.start_time:
            return self.STATUS_CREATED
        elif self.start_time <= now <= self.end_time:
            return self.STATUS_RUNNING
        else:
            return self.STATUS_COMPLETED

    def __str__(self):
        return f'Рассылка #{self.id} ({self.status})'


class MailingAttempt(models.Model):
    STATUS_SUCCESS = 'Успешно'
    STATUS_FAILED = 'Не успешно'

    STATUS_CHOICES = [
        (STATUS_SUCCESS, 'Успешно'),
        (STATUS_FAILED, 'Не успешно'),
    ]

    attempt_time = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата и время попытки'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        verbose_name='Статус'
    )
    server_response = models.TextField(
        blank=True,
        null=True,
        verbose_name='Ответ почтового сервера'
    )
    mailing = models.ForeignKey(
        Mailing,
        on_delete=models.CASCADE,
        verbose_name='Рассылка',
        related_name='attempts'
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        verbose_name='Клиент'
    )


    class Meta:
        verbose_name = 'Попытка отправки'
        verbose_name_plural = 'Попытки отправки'
        ordering = ['-attempt_time']

    def __str__(self):
        return f'{self.mailing} — {self.client} — {self.status} ({self.attempt_time})'

