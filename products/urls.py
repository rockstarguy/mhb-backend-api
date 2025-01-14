from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet

# Create a router and register the ProductViewSet
router = DefaultRouter()
router.register(r'products/list', ProductViewSet, basename='product')

# Include the router's URL patterns in the urlpatterns
urlpatterns = [
    path('', include(router.urls)),  # Include all router-generated URLs
]
