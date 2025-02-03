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

        customer_id = Customer.objects.get(user_id=user.id)

        # Retrieve user groups
        user_groups = list(user.groups.values_list('name', flat=True))

        return Response({
            "user": UserSerializer(user, context=self.get_serializer_context()).data,
            "groups": user_groups,  # Include user groups
            "customer_id": customer_id.id,
            "message": "Login successful"
        }, status=status.HTTP_200_OK)


class UserInfoViewSet(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserInfoSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)