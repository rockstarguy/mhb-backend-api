# serializers.py
from rest_framework import serializers
from django.contrib.auth.models import Group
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
        fields = [
            'id', 'user', 'customer_type', 'first_name', 'last_name', 'job_title', 'company_name', 
            'company_address', 'company_website', 'contact_email', 'contact_phone', 
            'secondary_contact_name', 'secondary_contact_email', 'secondary_contact_phone', 
            'notes'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def create(self, validated_data):
        # Extract necessary fields for user creation
        email = validated_data.pop('contact_email')  # Remove email from validated_data
        first_name = validated_data.get('first_name')
        last_name = validated_data.get('last_name')

        # Generate a username from email
        username = email # email.split('@')[0]
        
        # Generate a random password (or set a default one)
        password = email.split('@')[0]  # User.objects.make_random_password()

        # Create a User
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # Assign the user to the default "Customer" group
        customer_group, _ = Group.objects.get_or_create(name="Customer")
        user.groups.add(customer_group)

        # Create the Customer instance
        customer = Customer.objects.create(user=user, contact_email=email, **validated_data)

        return customer
