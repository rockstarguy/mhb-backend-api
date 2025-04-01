from django.core.exceptions import ObjectDoesNotExist
from django.contrib.auth.models import User
from accounts.serializers import UserSerializer, LoginSerializer, UserInfoSerializer
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.permissions import IsAuthenticated

from customers.models import Customer

class LoginViewSet(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]  # Allow login without authentication

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            return Response({"message": "Dados incorretos"}, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.validated_data

        # Retrieve user groups
        user_groups = list(user.groups.values_list('name', flat=True))

        # Try to get customer_id, exclude if not found
        try:
            customer = Customer.objects.get(user_id=user.id)
            customer_id = customer.id
        except ObjectDoesNotExist:
            customer_id = None

        response_data = {
            "user": UserSerializer(user, context=self.get_serializer_context()).data,
            "groups": user_groups,  # Include user groups
            "message": "Login successful"
        }

        # Only include customer_id if it exists
        if customer_id:
            response_data["customer_id"] = customer_id
            response_data["customer_type"] = customer.customer_type

        return Response(response_data, status=status.HTTP_200_OK)


class UserInfoViewSet(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserInfoSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)