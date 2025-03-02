from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CustomerViewSet, PasswordResetView

router = DefaultRouter()
router.register(r'customers', CustomerViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    path('api/password-reset/', PasswordResetView.as_view(), name='password-reset'),
]
