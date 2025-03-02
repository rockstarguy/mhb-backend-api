from rest_framework import viewsets
from .models import Customer
from .serializers import CustomerSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

# class CustomerViewSet(viewsets.ModelViewSet):
#     queryset = Customer.objects.all()
#     serializer_class = CustomerSerializer

class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all().order_by('-created_at')
    serializer_class = CustomerSerializer

    def get_permissions(self):
        """Allow unauthenticated users to create a customer but require authentication for other actions."""
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated()]

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = CustomerSerializer(queryset, many=True)
        return Response(serializer.data)

    def perform_create(self, serializer):
        # Remove `user=self.request.user` since the serializer auto-creates a user
        serializer.save()

    def perform_update(self, serializer):
        # Ensure the user field is not updated during customer update
        user = self.get_object().user  # Get the current associated user
        serializer.save(user=user)  # Retain the existing user during update



