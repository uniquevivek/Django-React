from celery import shared_task
from django.utils import timezone
from django.conf import settings
from datetime import datetime, timedelta
import requests
import json
from .models import FormSubmission, WhatsAppConfig, WhatsAppScheduleLog


@shared_task
def send_whatsapp_messages():
    """
    Task to send collected form submissions via WhatsApp
    Runs at configured time and prevents duplicate sends
    """
    try:
        # Get active config
        config = WhatsAppConfig.objects.filter(is_active=True).first()
        if not config:
            return {'status': 'error', 'message': 'No active WhatsApp configuration'}
        
        # Get today's submissions
        today = timezone.now().date()
        submissions = FormSubmission.objects.filter(created_at__date=today)
        
        if not submissions.exists():
            return {'status': 'success', 'message': 'No submissions for today', 'sent': 0}
        
        sent_count = 0
        failed_count = 0
        
        for submission in submissions:
            # Check if already sent (idempotency)
            already_sent = WhatsAppScheduleLog.objects.filter(
                submission=submission,
                scheduled_time__date=today,
                status='sent'
            ).exists()
            
            if already_sent:
                continue
            
            # Prepare message
            message = format_message(submission)
            
            # Send to WhatsApp
            response = send_to_whatsapp(
                message=message,
                target_number=config.target_number,
                target_type=config.target_type
            )
            
            # Log the attempt
            if response.get('success'):
                WhatsAppScheduleLog.objects.create(
                    submission=submission,
                    scheduled_time=timezone.now(),
                    status='sent',
                    response=response.get('response_data')
                )
                sent_count += 1
            else:
                WhatsAppScheduleLog.objects.create(
                    submission=submission,
                    scheduled_time=timezone.now(),
                    status='failed',
                    error=response.get('error')
                )
                failed_count += 1
        
        return {
            'status': 'success',
            'sent': sent_count,
            'failed': failed_count,
            'total': submissions.count()
        }
    
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


def format_message(submission):
    """Format submission data into WhatsApp message"""
    message = f"""
New Form Submission:
Name: {submission.name}
Phone: {submission.phone_number}
Email: {submission.email or 'N/A'}
Message: {submission.message or 'N/A'}
Time: {submission.created_at.strftime('%Y-%m-%d %H:%M:%S')}
    """.strip()
    return message


def send_to_whatsapp(message, target_number, target_type):
    """
    Send message via WhatsApp API
    Supports both single numbers and groups
    """
    try:
        api_key = settings.WHATSAPP_API_KEY
        api_url = settings.WHATSAPP_API_URL
        
        if not api_key or not api_url:
            return {
                'success': False,
                'error': 'WhatsApp API credentials not configured'
            }
        
        # Prepare payload based on target type
        if target_type == 'group':
            payload = {
                'to': target_number,  # Group ID
                'body': message,
                'type': 'text'
            }
        else:  # single
            payload = {
                'to': target_number,
                'body': message,
                'type': 'text'
            }
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        response = requests.post(
            api_url,
            json=payload,
            headers=headers,
            timeout=10
        )
        
        if response.status_code in [200, 201]:
            return {
                'success': True,
                'response_data': response.json()
            }
        else:
            return {
                'success': False,
                'error': f'API returned status {response.status_code}: {response.text}'
            }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


@shared_task
def cleanup_old_logs():
    """Delete WhatsApp logs older than 30 days"""
    thirty_days_ago = timezone.now() - timedelta(days=30)
    WhatsAppScheduleLog.objects.filter(scheduled_time__lt=thirty_days_ago).delete()
