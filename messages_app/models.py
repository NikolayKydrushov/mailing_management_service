from django.db import models

# Create your models here.

class Message(models.Model):
    subject = models.CharField(
        max_length=255,
        verbose_name='Тема письма',
        help_text='Краткий заголовок письма (до 255 символов)'
    )
    body = models.TextField(
        verbose_name='Тело письма',
        help_text='Основной текст сообщения'
    )

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        ordering = ['-id']  # Новые сообщения сверху

    def __str__(self):
        return self.subject