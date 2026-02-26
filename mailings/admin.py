from django.contrib import admin
from .models import Mailing

# Register your models here.

@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = ('id', 'status', 'start_time', 'end_time', 'message', 'recipients_count')
    list_filter = ('start_time', 'end_time')
    search_fields = ('message__subject',)
    filter_horizontal = ('recipients',)  # Удобный интерфейс для ManyToMany

    def recipients_count(self, obj):
        return obj.recipients.count()
    recipients_count.short_description = 'Количество получателей'
