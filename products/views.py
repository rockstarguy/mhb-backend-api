from rest_framework import generics, filters
from django.utils.dateparse import parse_date
from rest_framework.views import APIView  # Correct import
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from rest_framework.exceptions import NotFound
from django.shortcuts import get_object_or_404
from django.db.models import Q
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.decorators import action

from .models import *
from .serializers import *

class ProductPagination(PageNumberPagination):
    page_size_query_param = 'pageSize'  # Enable pageSize customization


class ProductViewSet(viewsets.ModelViewSet):
    """
    A viewset for viewing, creating, and editing product instances.
    """
    queryset = Product.objects.all().order_by('-created_at')
    serializer_class = ProductSerializer
    pagination_class = ProductPagination
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        """
        Override the list method to customize response.
        """
        queryset = self.get_queryset()

        # ✅ Get the category filter from the request query parameters
        category_id = self.request.query_params.get('category', None)
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        # ✅ Apply pagination
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        # ✅ Serialize and return the response
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        """
        Override the create method to handle product creation.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Optionally perform custom logic before saving the product
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def perform_create(self, serializer):
        """
        Save the new product instance.
        """
        serializer.save()



# ViewSet for Category model
class CategoryViewSet(viewsets.ModelViewSet):
    """
    A viewset for viewing and editing category instances.
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = CategorySerializer(queryset, many=True)
        return Response(serializer.data)


# ViewSet for Supplier model
class SupplierViewSet(viewsets.ModelViewSet):
    """
    A viewset for viewing and editing supplier instances.
    """
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = SupplierSerializer(queryset, many=True)
        return Response(serializer.data)


# ViewSet for UnitOfMeasure model
class UnitOfMeasureViewSet(viewsets.ModelViewSet):
    """
    A viewset for viewing and editing unit of measure instances.
    """
    queryset = UnitOfMeasure.objects.all()
    serializer_class = UnitOfMeasureSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = UnitOfMeasureSerializer(queryset, many=True)
        return Response(serializer.data)


# class LowStockProductListView(viewsets.ModelViewSet):
#     """
#     API view to list products with stock quantity below 10.
#     """
   
#     queryset = Product.objects.filter(stock_quantity__lt=10)
#     serializer_class = LowStockProductSerializer
#     pagination_class = ProductPagination
#     permission_classes = [IsAuthenticated]

#     def list(self, request, *args, **kwargs):
#         """
#         Override the list method to customize response.
#         """
#         queryset = self.filter_queryset(self.get_queryset())
#         page = self.paginate_queryset(queryset)
#         if page is not None:
#             serializer = self.get_serializer(page, many=True)
#             return self.get_paginated_response(serializer.data)

#         serializer = self.get_serializer(queryset, many=True)
#         return Response(serializer.data)
    
class LowStockProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet to list products with stock quantity below 10.
    """
    serializer_class = LowStockProductSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Product.objects.filter(stock_quantity__lt=10)


class QuotationRequestViewSet(viewsets.ModelViewSet):
    """
    A view to handle QuotationRequest creation along with multiple QuotationItems.
    """
    queryset = QuotationRequest.objects.all().prefetch_related('items__product', 'customer').order_by('-created_at')
    serializer_class = QuotationRequestSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        """
        Override the list method to support searching by customer name, customer reference,
        quotation number, status, and valid until date.
        """
        queryset = self.get_queryset()
        customer_id = request.query_params.get('customer_id', None)

        # Get search parameters from query params
        quotation_number = request.query_params.get('quotation_number')
        status = request.query_params.get('status')
        # customer_reference = request.query_params.get('customer_reference')
        # valid_until = request.query_params.get('valid_until')

        if customer_id:
            queryset = queryset.filter(customer_id=customer_id, status__in=[status, 'Rejected']) 

            # Apply filters dynamically
            # if customer_reference:
            #     queryset = queryset.filter(customer_id=customer_id, status=status, customer__reference__icontains=customer_reference)

            if quotation_number:
                queryset = queryset.filter(customer_id=customer_id, status__in=[status, 'Rejected'], quotation_number__icontains=quotation_number)
        else:
            queryset = queryset.filter(status=status) 

            # if valid_until:
            #     queryset = queryset.filter(customer_id=customer_id, status=status, valid_until=valid_until)

        # Use pagination if available
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


    @action(detail=True, methods=['patch'], url_path='approve')
    def approve_quotation(self, request, pk=None):
        """
        Custom action to approve a quotation request and create a payment.
        """
        quotation_request = self.get_object()

        # Check if already approved
        if quotation_request.status == 'Approved':
            return Response({"detail": "Quotation request is already approved."}, status=status.HTTP_400_BAD_REQUEST)

        # Calculate total amount from Quotation Items
        total_amount = quotation_request.total_amount

        # Calculate total quantity from Quotation Items
        total_quantity = QuotationItem.objects.filter(
            quotation_request=quotation_request
        ).aggregate(Sum('quantity'))['quantity__sum'] or 0  # Default to 0 if no items exist

        # Create payment record
        payment = Payment.objects.create(
            quotation_request=quotation_request,
            amount_paid=total_amount,
            total_quantity=total_quantity  # Store total quantity
        )

        # Update status and amount_paid in QuotationRequest
        quotation_request.status = 'Approved'
        quotation_request.amount_paid = total_amount  # Save the amount paid
        quotation_request.save()

        return Response({
            "detail": "Quotation request approved successfully.",
            "quotation_id": quotation_request.id,
            "amount_paid": total_amount,
            "total_quantity": total_quantity,
            "payment_id": payment.id
        }, status=status.HTTP_200_OK)


    @action(detail=True, methods=['patch'], url_path='reject')
    def reject_quotation(self, request, pk=None):
        """
        Custom action to reject a quotation request.
        """
        quotation_request = self.get_object()

        # Check if already rejected
        if quotation_request.status == 'Rejected':
            return Response({"detail": "Quotation request is already rejected."}, status=status.HTTP_400_BAD_REQUEST)

        # Update status in QuotationRequest
        quotation_request.status = 'Rejected'
        quotation_request.save()

        return Response({
            "detail": "Quotation request rejected successfully.",
            "quotation_id": quotation_request.id,
            "status": quotation_request.status
        }, status=status.HTTP_200_OK)


    def create(self, request, *args, **kwargs):
        """
        Create a QuotationRequest with multiple QuotationItems.
        """
        quotation_request_data = {key: value for key, value in request.data.items() if key != 'quotation_items'}
        quotation_items_data = request.data.get('quotation_items', [])

        # Validate and save QuotationRequest
        quotation_request_serializer = self.get_serializer(data=quotation_request_data)
        quotation_request_serializer.is_valid(raise_exception=True)
        quotation_request = quotation_request_serializer.save()

        # Validate and save each QuotationItem
        errors = []
        for item_data in quotation_items_data:
            item_data['quotation_request'] = quotation_request.id  # Link item to the QuotationRequest
            item_serializer = QuotationItemSerializer(data=item_data)
            if item_serializer.is_valid():
                item_serializer.save()
            else:
                errors.append(item_serializer.errors)

        if errors:
            return Response({'quotation_items_errors': errors}, status=status.HTTP_400_BAD_REQUEST)

        return Response(quotation_request_serializer.data, status=status.HTTP_201_CREATED)



class PaymentViewSet(viewsets.ModelViewSet):
    """
    View to handle payments.
    """
    queryset = Payment.objects.all().select_related('quotation_request__customer')  # Optimize query
    serializer_class = PaymentSerializer
    parser_classes = (MultiPartParser, FormParser)  # Enable file uploads
    permission_classes = [IsAuthenticated]  # Restrict access to authenticated users

    def get_queryset(self):
        """
        Optionally filter payments by `quotation_request` ID.
        """
        queryset = self.queryset
        quotation_request_id = self.request.query_params.get('quotation_request_id')

        if quotation_request_id:
            queryset = queryset.filter(quotation_request_id=quotation_request_id)

        return queryset

    def perform_create(self, serializer):
        """Associate payment with the logged-in user (if needed)"""
        serializer.save()


class ProofOfPaymentViewSet(viewsets.ModelViewSet):
    serializer_class = ProofOfPaymentSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)  # Handle file uploads

    def get_queryset(self):
        queryset = ProofOfPayment.objects.all().select_related()
        payment_id = self.request.query_params.get('payment_id', None)
        if payment_id:
            queryset = queryset.filter(payment_id=payment_id)
        return queryset

    def list(self, request, *args, **kwargs):
        """Handles GET requests with filtering by payment_id"""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request, *args, **kwargs):
        """Handles proof of payment image upload"""
        serializer = self.get_serializer(data=request.data)
        print(request.data.get('payment'))

        if serializer.is_valid():

            payment = Payment.objects.get(id=request.data.get('payment'))

            if payment.payment_status == "Pending":
                payment.payment_status = "Reviewing"
                payment.save()

            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class NotesViewSet(viewsets.ModelViewSet):
    """
    API endpoint to create and retrieve payment notes.
    """
    queryset = Notes.objects.all().order_by('-created_at')  # Latest first
    serializer_class = NotesSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        """
        Automatically assigns the logged-in user to the note.
        """
        serializer.save(user=self.request.user)

   
    def by_payment(self, request):
        """
        Get notes filtered by payment_id.
        Example: /api/notes/by_payment/?payment_id=1
        """
        payment_id = request.query_params.get('payment_id')
        if not payment_id:
            return Response({"error": "payment_id is required"}, status=400)

        notes = self.queryset.filter(payment_id=payment_id)
        serializer = self.get_serializer(notes, many=True)
        return Response(serializer.data)



class BulkProductUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]  # Handles file uploads

    def post(self, request, *args, **kwargs):
        serializer = BulkProductUploadSerializer(data=request.data)

        if serializer.is_valid():
            result = serializer.save()
            return Response(result, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class PaymentsReviewingView(generics.ListAPIView):
    serializer_class = PaymentReviewSerializer
    permission_classes = [IsAuthenticated]  # Change if you want public access

    def get_queryset(self):
        """Retrieve payments filtered by payment_status"""
        queryset = Payment.objects.all().order_by('-payment_date')

        payment_status = self.request.query_params.get('payment_status', None)
        if payment_status is not None:  # Ensure `payment_status` exists before filtering
            queryset = queryset.filter(payment_status=payment_status)

        return queryset
    
class UpdatePaymentStatusView(generics.UpdateAPIView):
    """Updates the payment status to 'Completed'"""
    permission_classes = [IsAuthenticated]
    serializer_class = PaymentReviewSerializer  # Use the same serializer
    
    def put(self, request, pk=None):
        payment = get_object_or_404(Payment, pk=pk)

        quotation_status = QuotationRequest.objects.get(id=payment.quotation_request_id)
        quotation_status.status = "Completed"
        quotation_status.save()

        payment.payment_status = Payment.PaymentStatus.COMPLETED
        payment.save()
        return Response({"message": "Payment marked as completed."}, status=status.HTTP_200_OK)

class PaymentSearchView(generics.ListAPIView):
    serializer_class = PaymentSearchPaymentDateSerializer

    def get_queryset(self):
        queryset = Payment.objects.all()
        
        # Get start_date and end_date from request parameters
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')

        # Filter by payment_date range if both dates are provided
        if start_date and end_date:
            try:
                start_date = parse_date(start_date)
                end_date = parse_date(end_date)
                if start_date and end_date:
                    queryset = queryset.filter(payment_date__range=[start_date, end_date], payment_status="Completed")
            except ValueError:
                return queryset.none()  # Return empty queryset if date parsing fails

        return queryset

    def get(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    

#########################################
###### Customer Views ###################
#########################################

class ProductCustomerPagination(PageNumberPagination):
    page_size = 10  # Show 10 products per page
    page_size_query_param = 'page_size'
    max_page_size = 100

class ProductCustomerListViewSet(viewsets.ModelViewSet):
    serializer_class = ProductCustomerListSerializer
    queryset = Product.objects.select_related('category', 'supplier', 'units_of_measure').all()
    pagination_class = ProductPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ['product_code']
    permission_classes = [IsAuthenticated]


class QuotationItemViewSet(viewsets.ModelViewSet):
    serializer_class = QuotationItemSerializer
    queryset = QuotationItem.objects.all()
    permission_classes = [IsAuthenticated]



class QuotationRequestStatusUpdateViewSet(viewsets.ViewSet):
    """
    A ViewSet to update the status of an existing QuotationRequest to 'Submitted'.
    """
    permission_classes = [IsAuthenticated]

    def update_status(self, request, pk=None):
        """
        Update the status of a specific QuotationRequest to 'Submitted'.
        """
        quotation_request = get_object_or_404(QuotationRequest, pk=pk)

        # Validate and update status
        serializer = QuotationRequestStatusUpdateSerializer(quotation_request, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Quotation request status updated to Submitted."}, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class QuotationItemByRequestAPIView(APIView):
    """
    API View to manage Quotation Items for a specific Quotation Request ID.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, quotation_request_id):
        """
        Retrieve all quotation items that belong to the given quotation request ID.
        """
        quotation_items = QuotationItem.objects.filter(quotation_request_id=quotation_request_id)
        
        if not quotation_items.exists():
            return Response({"message": "No items found for this quotation request."}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = QuotationItemSerializer(quotation_items, many=True)
        return Response(serializer.data)


    def delete(self, request, quotation_request_id, quotation_item_id):
        """
        Delete a specific Quotation Item and update the total amount in QuotationRequest.
        """
        try:
            quotation_item = QuotationItem.objects.get(id=quotation_item_id, quotation_request_id=quotation_request_id)
        except QuotationItem.DoesNotExist:
            return Response({"message": "Quotation Item not found."}, status=status.HTTP_404_NOT_FOUND)

        # Get associated quotation request
        quotation_request = quotation_item.quotation_request
        
        # Delete the item
        quotation_item.delete()

        # Update the total amount in QuotationRequest
        new_total = quotation_request.items.aggregate(total=Sum('subtotal'))['total'] or 0.00
        quotation_request.total_amount = new_total
        quotation_request.save(update_fields=['total_amount'])

        return Response({"message": "Quotation Item deleted successfully.", "new_total_amount": new_total}, status=status.HTTP_204_NO_CONTENT)


class OrderTrackingViewSet(viewsets.ViewSet):
    """
    API to manage order tracking.
    """

    def retrieve(self, request, pk=None):
        """Get Order Tracking by Payment ID"""
        try:
            order_tracking = OrderTracking.objects.get(payment_id=pk)
            serializer = OrderTrackingSerializer(order_tracking)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except OrderTracking.DoesNotExist:
            return Response({"error": "Order tracking not found for this payment."}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['patch'], url_path='update-status')
    def update_status(self, request, pk=None):
        """
        Update order tracking status and tracking number.
        """
        try:
            order_tracking = OrderTracking.objects.get(payment_id=pk)
            status_value = request.data.get("status")
            shipping_provider = request.data.get("shipping_provider", None)
            tracking_number = request.data.get("tracking_number", None)

            # Update fields if provided
            if status_value:
                order_tracking.status = status_value

            if shipping_provider:
                order_tracking.shipping_provider = shipping_provider

            if tracking_number:
                order_tracking.tracking_number = tracking_number

            # Save the updated tracking details
            order_tracking.save()

            return Response(
                {"message": "Order tracking updated successfully."},
                status=status.HTTP_200_OK,
            )
        except OrderTracking.DoesNotExist:
            return Response({"error": "Order tracking not found for this payment."}, status=status.HTTP_404_NOT_FOUND)


class PaymenTotalAmountPaidViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer

    @action(detail=False, methods=['get'], url_path='total-reviewing')
    def total_reviewing_amount(self, request):
        """
        Returns the total amount paid for payments with status 'Reviewing'.
        """
        total_amount = Payment.objects.filter(payment_status=Payment.PaymentStatus.REVIEWING).aggregate(Sum('amount_paid'))['amount_paid__sum'] or 0

        return Response({"total_reviewing_amount": total_amount}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'], url_path='total-completed')
    def total_completed_payments(self, request):
        """
        API endpoint to get the total amount_paid for payments with 'Completed' status.
        """
        total_amount = Payment.objects.filter(payment_status=Payment.PaymentStatus.COMPLETED).aggregate(total=Sum('amount_paid'))['total'] or 0

        return Response({"total_completed_amount": total_amount}, status=status.HTTP_200_OK)











# class OrderNotesHistoryRetrieveSet(viewsets.ModelViewSet):
#     serializer_class = NotesSerializer
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         # print(request.query_params.get('order_id'))
#         queryset = OrderNotesHistory.objects.filter(order=request.query_params.get('order_id')).order_by('-created')

#         # print(queryset)

#         serializer = self.serializer_class(queryset, many=True)
#         return Response(serializer.data)

# class QuotationRequestViewSet(viewsets.ModelViewSet):
#     """
#     A view to handle QuotationRequest creation along with multiple QuotationItems.
#     """
#     queryset = QuotationRequest.objects.all()
#     serializer_class = QuotationRequestSerializer
#     permission_classes = [IsAuthenticated]

#     # queryset = Product.objects.all()
#     # serializer_class = ProductSerializer
#     # pagination_class = ProductPagination
    

#     def list(self, request, *args, **kwargs):
#         """
#         Override the list method to customize response.
#         """
#         queryset = self.filter_queryset(self.get_queryset())
#         page = self.paginate_queryset(queryset)
#         if page is not None:
#             serializer = self.get_serializer(page, many=True)
#             return self.get_paginated_response(serializer.data)

#         serializer = self.get_serializer(queryset, many=True)
#         return Response(serializer.data)


#     def create(self, request, *args, **kwargs):
#         # Extract QuotationRequest data
#         quotation_request_data = {
#             key: value for key, value in request.data.items() if key != 'quotation_items'
#         }

#         # Extract QuotationItem data
#         quotation_items_data = request.data.get('quotation_items', [])

#         # Validate and save QuotationRequest
#         quotation_request_serializer = self.get_serializer(data=quotation_request_data)
#         quotation_request_serializer.is_valid(raise_exception=True)
#         quotation_request = quotation_request_serializer.save()

#         # Validate and save each QuotationItem
#         errors = []
#         for item_data in quotation_items_data:
#             item_data['quotation_request'] = quotation_request.id  # Link item to the QuotationRequest
#             item_serializer = QuotationItemSerializer(data=item_data)
#             if item_serializer.is_valid():
#                 item_serializer.save()
#             else:
#                 errors.append(item_serializer.errors)

#         # Handle any errors during QuotationItem creation
#         if errors:
#             return Response({'quotation_items_errors': errors}, status=status.HTTP_400_BAD_REQUEST)

#         # Return the created QuotationRequest with associated QuotationItems
#         return Response(quotation_request_serializer.data, status=status.HTTP_201_CREATED)