from django.contrib import admin
from .models import Message

# Register your models here.

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'body_preview')
    list_filter = ('subject',)
    search_fields = ('subject', 'body')
    ordering = ('-id',)

    def body_preview(self, obj):
        """Показывает превью тела письма (первые 100 символов)"""
        return obj.body[:100] + '...' if len(obj.body) > 100 else obj.body
    body_preview.short_description = 'Превью тела'