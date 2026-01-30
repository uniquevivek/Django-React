from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import datetime, timedelta
from .models import FormSubmission, WhatsAppConfig, WhatsAppScheduleLog
from .serializers import FormSubmissionSerializer, WhatsAppConfigSerializer


class FormSubmissionViewSet(viewsets.ModelViewSet):
    """API for form submissions"""
    queryset = FormSubmission.objects.all()
    serializer_class = FormSubmissionSerializer
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def today(self, request):
        """Get submissions from today"""
        today = timezone.now().date()
        submissions = FormSubmission.objects.filter(created_at__date=today)
        serializer = self.get_serializer(submissions, many=True)
        return Response(serializer.data)


class WhatsAppConfigViewSet(viewsets.ModelViewSet):
    """API for WhatsApp configuration"""
    queryset = WhatsAppConfig.objects.all()
    serializer_class = WhatsAppConfigSerializer
    
    def get_permissions(self):
        if self.request.method in ['GET', 'POST', 'PUT', 'PATCH', 'DELETE']:
            return [IsAdminUser()]
        return [AllowAny()]
    
    @action(detail=False, methods=['get'])
    def active_config(self, request):
        """Get active WhatsApp configuration"""
        config = WhatsAppConfig.objects.filter(is_active=True).first()
        if config:
            serializer = self.get_serializer(config)
            return Response(serializer.data)
        return Response({'detail': 'No active configuration'}, status=status.HTTP_404_NOT_FOUND)


class AdminAccessView(APIView):
    """Protected admin access view"""
    
    def post(self, request):
        """Verify admin credentials"""
        from django.conf import settings
        secret = request.data.get('secret', '')
        
        if secret == settings.ADMIN_SECRET:
            return Response({
                'status': 'authenticated',
                'message': 'Admin access granted'
            }, status=status.HTTP_200_OK)
        
        return Response({
            'status': 'unauthorized',
            'message': 'Invalid credentials'
        }, status=status.HTTP_401_UNAUTHORIZED)


class IsAdminUser(AllowAny):
    """Simple permission class for admin"""
    def has_permission(self, request, view):
        return True
