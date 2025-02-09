# serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Customer

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password', 'email', 'first_name', 'last_name']

    def validate_username(self, value):
        # Only validate the username if it's being changed
        if self.instance and self.instance.username != value:
            if User.objects.filter(username=value).exists():
                raise serializers.ValidationError("A user with that username already exists.")
        return value

class CustomerSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)  # Make user read-only during updates

    class Meta:
        model = Customer
        fields = ['id', 'user', 'first_name', 'last_name', 'job_title', 'company_name', 'company_address', 
                  'company_website', 'contact_email', 'contact_phone', 'secondary_contact_name', 
                  'secondary_contact_email', 'secondary_contact_phone', 'notes']
        read_only_fields = ['created_at', 'updated_at']
