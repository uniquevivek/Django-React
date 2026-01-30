from django.db import models
from django.utils import timezone

class FormSubmission(models.Model):
    name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)
    message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Form Submission'
        verbose_name_plural = 'Form Submissions'
    
    def __str__(self):
        return f"{self.name} - {self.phone_number}"


class WhatsAppConfig(models.Model):
    """Admin configuration for WhatsApp scheduling"""
    TRIGGER_TIME_CHOICES = [
        ('18:00', '6:00 PM'),
        ('18:30', '6:30 PM'),
        ('19:00', '7:00 PM'),
        ('19:30', '7:30 PM'),
        ('20:00', '8:00 PM'),
        ('20:30', '8:30 PM'),
        ('21:00', '9:00 PM'),
        ('21:30', '9:30 PM'),
        ('22:00', '10:00 PM'),
    ]
    
    TARGET_TYPE_CHOICES = [
        ('single', 'Single Number'),
        ('group', 'WhatsApp Group'),
    ]
    
    trigger_time = models.CharField(
        max_length=5, 
        choices=TRIGGER_TIME_CHOICES, 
        default='19:00',
        help_text="Time to trigger WhatsApp sending"
    )
    target_type = models.CharField(
        max_length=10,
        choices=TARGET_TYPE_CHOICES,
        default='single'
    )
    target_number = models.CharField(
        max_length=50,
        help_text="WhatsApp number or group ID"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'WhatsApp Configuration'
        verbose_name_plural = 'WhatsApp Configurations'
    
    def __str__(self):
        return f"WhatsApp Config - {self.trigger_time}"


class WhatsAppScheduleLog(models.Model):
    """Track when messages are sent to prevent duplicates"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
    ]
    
    submission = models.ForeignKey(FormSubmission, on_delete=models.CASCADE)
    scheduled_time = models.DateTimeField()
    sent_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    response = models.JSONField(null=True, blank=True)
    error = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-scheduled_time']
        verbose_name = 'WhatsApp Schedule Log'
        verbose_name_plural = 'WhatsApp Schedule Logs'
    
    def __str__(self):
        return f"{self.submission.name} - {self.status}"
