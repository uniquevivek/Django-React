from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FormSubmissionViewSet, WhatsAppConfigViewSet, AdminAccessView

router = DefaultRouter()
router.register(r'form', FormSubmissionViewSet)
router.register(r'config', WhatsAppConfigViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('admin-access/', AdminAccessView.as_view(), name='admin-access'),
]
