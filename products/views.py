from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination

from .models import *
from .serializers import ProductSerializer, CategorySerializer, SupplierSerializer, UnitOfMeasureSerializer


class ProductPagination(PageNumberPagination):
    page_size_query_param = 'pageSize'  # Enable pageSize customization


class ProductViewSet(viewsets.ModelViewSet):
    """
    A viewset for viewing, creating, and editing product instances.
    """
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    pagination_class = ProductPagination
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        """
        Override the list method to customize response.
        """
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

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