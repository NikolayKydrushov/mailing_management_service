from django.db import models

# Create your models here.

class Client(models.Model):
    email = models.EmailField(
        unique=True,
        verbose_name='Email',
        help_text='Уникальный адрес электронной почты клиента'
    )
    full_name = models.CharField(
        max_length=255,
        verbose_name='Ф. И. О.',
        help_text='Полное имя клиента'
    )
    comment = models.TextField(
        blank=True,
        null=True,
        verbose_name='Комментарий',
        help_text='Дополнительная информация о клиенте'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'Получатель рассылки'
        verbose_name_plural = 'Получатели рассылок'
        ordering = ['full_name']

    def __str__(self):
        return f'{self.full_name} ({self.email})'
