from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.

ROLE_USER = 'user'
ROLE_MANAGER = 'manager'

ROLE_CHOICES = [
    (ROLE_USER, 'Пользователь'),
    (ROLE_MANAGER, 'Менеджер'),
]

class CustomUser(AbstractUser):
    email = models.EmailField('email address', unique=True)
    is_email_confirmed = models.BooleanField(default=False)
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_USER
    )
    confirmation_token = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='Токен подтверждения'
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email
