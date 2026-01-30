from rest_framework import serializers
from .models import FormSubmission, WhatsAppConfig


class FormSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormSubmission
        fields = ['id', 'name', 'phone_number', 'email', 'message', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_name(self, value):
        if not value or len(value.strip()) == 0:
            raise serializers.ValidationError("Name is required and cannot be empty.")
        return value
    
    def validate_phone_number(self, value):
        if not value or len(value.strip()) == 0:
            raise serializers.ValidationError("Phone number is required.")
        # Basic validation - can be enhanced
        if not value.replace('+', '').replace('-', '').isdigit():
            raise serializers.ValidationError("Phone number must contain only digits, +, or -")
        return value


class WhatsAppConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = WhatsAppConfig
        fields = ['id', 'trigger_time', 'target_type', 'target_number', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
