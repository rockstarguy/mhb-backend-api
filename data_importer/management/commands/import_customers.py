# import_customers.py
import json
from django.core.management.base import BaseCommand

from django.contrib.auth.models import User
from customers.models import *
from customers.serializers import CustomerSerializer

class Command(BaseCommand):
    help = 'Import customers and associated users from JSON data'

    def handle(self, *args, **kwargs):
        with open('/Users/hheramis/Documents/Projects/python/aaljproductinv/initial_data/customers.json', 'r') as f:
            data = json.load(f)
        
        # Loop over each customer and create the Customer object
        for customer_data in data['customers']:
            # Extract user data and create the user
            user_data = customer_data['user']
            user = User.objects.create_user(
                username=user_data['username'],
                password=user_data['password'],
                email=user_data['email'],
                first_name=user_data['first_name'],
                last_name=user_data['last_name']
            )
            
            # Now create the customer, linking it to the created user
            customer = Customer.objects.create(
                user=user,
                first_name=customer_data['first_name'],
                last_name=customer_data['last_name'],
                job_title=customer_data.get('job_title', ''),
                company_name=customer_data['company_name'],
                company_address=customer_data['company_address'],
                company_website=customer_data.get('company_website', ''),
                contact_email=customer_data['contact_email'],
                contact_phone=customer_data.get('contact_phone', ''),
                secondary_contact_name=customer_data.get('secondary_contact_name', ''),
                secondary_contact_email=customer_data.get('secondary_contact_email', ''),
                secondary_contact_phone=customer_data.get('secondary_contact_phone', ''),
                notes=customer_data.get('notes', '')
            )
            
            self.stdout.write(self.style.SUCCESS(f"Successfully created customer {customer.company_name}"))

