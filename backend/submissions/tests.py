from django.test import TestCase
from rest_framework.test import APIClient
from .models import FormSubmission, WhatsAppConfig


class FormSubmissionTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
    
    def test_create_submission(self):
        """Test creating a form submission"""
        data = {
            'name': 'John Doe',
            'phone_number': '+1234567890',
            'email': 'john@example.com',
            'message': 'Test message'
        }
        response = self.client.post('/api/submissions/form/', data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(FormSubmission.objects.count(), 1)
    
    def test_create_submission_missing_name(self):
        """Test validation - missing name"""
        data = {
            'phone_number': '+1234567890',
        }
        response = self.client.post('/api/submissions/form/', data, format='json')
        self.assertEqual(response.status_code, 400)
    
    def test_get_today_submissions(self):
        """Test getting today's submissions"""
        FormSubmission.objects.create(
            name='John Doe',
            phone_number='+1234567890'
        )
        response = self.client.get('/api/submissions/form/today/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
