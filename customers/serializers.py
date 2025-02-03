# serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Customer

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password', 'email', 'first_name', 'last_name']

class CustomerSerializer(serializers.ModelSerializer):
    user = UserSerializer()

    class Meta:
        model = Customer
        fields = ['id', 'user', 'first_name', 'last_name', 'job_title', 'company_name', 'company_address', 
                  'company_website', 'contact_email', 'contact_phone', 'secondary_contact_name', 
                  'secondary_contact_email', 'secondary_contact_phone', 'notes']
