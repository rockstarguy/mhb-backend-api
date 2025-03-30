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
    ProofOfPaymentViewSet,
    NotesViewSet,
    ProductCustomerListViewSet,
    QuotationItemViewSet,
    QuotationRequestStatusUpdateViewSet,
    QuotationItemByRequestAPIView,
    BulkProductUploadView,
    PaymentsReviewingView,
    UpdatePaymentStatusView,
    PaymentSearchView,
    OrderTrackingViewSet,
    PaymenTotalAmountPaidViewSet
)

# Create a router and register viewsets
router = DefaultRouter()

# Register all viewsets with their respective routes
router.register(r'products/list', ProductViewSet, basename='product')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'suppliers', SupplierViewSet, basename='supplier')
router.register(r'units-of-measure', UnitOfMeasureViewSet, basename='unit-of-measure')
router.register(r'low-stock-products', LowStockProductViewSet, basename='low-stock-product')
router.register(r'quotation-requests', QuotationRequestViewSet, basename='quotation-request')
router.register(r'payments', PaymentViewSet, basename='payment')
router.register(r'proof-of-payment', ProofOfPaymentViewSet, basename='proof-of-payment')
router.register(r'payment-notes', NotesViewSet, basename='notes')
router.register(r'order-tracking', OrderTrackingViewSet, basename='order-tracking')
router.register(r'total-payments', PaymenTotalAmountPaidViewSet, basename='total-payment')

#################### Customer Url #############################
router.register(r'customer/products', ProductCustomerListViewSet, basename='product-customer-list')
router.register(r'customer/quotation-item', QuotationItemViewSet, basename='quotation-item')


urlpatterns = [
    path('api/', include(router.urls)),  # Include all router-generated routes under the 'api/' path

    path('api/payments-reviewing/', PaymentsReviewingView.as_view(), name='payments-reviewing'),
    path('api/payments-status/<int:pk>/complete/', UpdatePaymentStatusView.as_view(), name='update-payment-status'),
    path('api/payments-search/', PaymentSearchView.as_view(), name='payment-search'),

    path('api/upload-bulk-products/', BulkProductUploadView.as_view(), name='upload-bulk-products'),

    path('api/quotation-requests/<int:pk>/update-status/', QuotationRequestStatusUpdateViewSet.as_view({'patch': 'update_status'}), name='quotation-request-update-status'),

    path('api/quotation-requests/<int:quotation_request_id>/items/', 
         QuotationItemByRequestAPIView.as_view(), name='quotation-request-items'),
    
    path('api/quotation-requests/<int:quotation_request_id>/items/<int:quotation_item_id>/', 
         QuotationItemByRequestAPIView.as_view(), name='quotation-item-delete'),

]
