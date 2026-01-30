from django.contrib import admin
from .models import FormSubmission, WhatsAppConfig, WhatsAppScheduleLog


@admin.register(FormSubmission)
class FormSubmissionAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone_number', 'email', 'created_at']
    search_fields = ['name', 'phone_number', 'email']
    list_filter = ['created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(WhatsAppConfig)
class WhatsAppConfigAdmin(admin.ModelAdmin):
    list_display = ['trigger_time', 'target_type', 'target_number', 'is_active', 'updated_at']
    list_filter = ['is_active', 'target_type']


@admin.register(WhatsAppScheduleLog)
class WhatsAppScheduleLogAdmin(admin.ModelAdmin):
    list_display = ['submission', 'scheduled_time', 'status', 'sent_at']
    list_filter = ['status', 'scheduled_time']
    search_fields = ['submission__name']
    readonly_fields = ['submission', 'scheduled_time', 'sent_at', 'response', 'error']
