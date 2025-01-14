from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, CategoryViewSet, SupplierViewSet, UnitOfMeasureViewSet

router = DefaultRouter()
router.register(r'products/list', ProductViewSet)
router.register(r'categories', CategoryViewSet)
router.register(r'suppliers', SupplierViewSet)
router.register(r'units-of-measure', UnitOfMeasureViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
]
