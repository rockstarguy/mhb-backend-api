from django.contrib.auth.models import User
from rest_framework import viewsets, serializers, status, views
from .models import Customer
from .serializers import CustomerSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.core.exceptions import ObjectDoesNotExist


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


class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_email(self, value):
        """Ensure the email exists in the database."""
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email does not exist.")
        return value

    def update_password(self):
        """Update the password for the user."""
        email = self.validated_data['email']
        new_password = self.validated_data['new_password']
        
        try:
            user = User.objects.get(email=email)
            user.set_password(new_password)
            user.save()
            return user
        except ObjectDoesNotExist:
            raise serializers.ValidationError("User with this email does not exist.")

class PasswordResetView(views.APIView):
    permission_classes = []  # Allow unauthenticated users

    def post(self, request):
        serializer = PasswordResetSerializer(data=request.data)
        if serializer.is_valid():
            serializer.update_password()
            return Response({"message": "Password reset successfully."}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
