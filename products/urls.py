from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProductViewSet,
    CategoryViewSet,
    SupplierViewSet,
    UnitOfMeasureViewSet,
    LowStockProductViewSet,
    QuotationRequestViewSet,
    PaymentViewSet,
    NotesViewSet,
)

# Create a router and register viewsets
router = DefaultRouter()

# Register all viewsets with their respective routes
router.register(r'products/list', ProductViewSet, basename='product')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'suppliers', SupplierViewSet, basename='supplier')
router.register(r'units-of-measure', UnitOfMeasureViewSet, basename='unitofmeasure')
router.register(r'low-stock-products', LowStockProductViewSet, basename='lowstockproduct')
router.register(r'quotation-requests', QuotationRequestViewSet, basename='quotationrequest')
router.register(r'payments', PaymentViewSet, basename='payment')
router.register(r'payment-notes', NotesViewSet, basename='notes')

urlpatterns = [
    path('api/', include(router.urls)),  # Include all router-generated routes under the 'api/' path
]
