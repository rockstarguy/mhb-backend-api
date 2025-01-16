import uuid
from django.db import models
from django.contrib.auth.models import User  # Assuming User handles customer accounts
from datetime import timedelta, date

from customers.models import Customer



class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

class UnitOfMeasure(models.Model):
    abbreviation = models.CharField(max_length=50, unique=True, blank=True, null=True)
    name = models.CharField(max_length=100, unique=True, blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

class Supplier(models.Model):
    name = models.CharField(max_length=100)
    contact_email = models.EmailField()
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField()

    def __str__(self):
        return self.name

class Product(models.Model):
    ITEM_TAX_TYPES = [
        ('Regular', 'Regular'),
        ('Exempt', 'Exempt'),
        # Add other tax types if applicable
    ]
    ITEM_TYPES = [
        ('Purchased', 'Purchased'),
        ('Manufactured', 'Manufactured'),
        # Add other item types if applicable
    ]
    ITEM_STATUS = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
    ]

    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='products')
    description = models.TextField(blank=True, null=True)
    opex_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True,
        help_text="Operational expense related to the product"
    )
    seller_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,)
    retailer_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,)
    regular_price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.PositiveIntegerField()
    reorder_level = models.PositiveIntegerField(help_text="Quantity at which the product needs to be reordered.")

    # Mandatory for product creation
    item_tax_type = models.CharField(max_length=50, choices=ITEM_TAX_TYPES, default='Regular')
    item_type = models.CharField(max_length=50, choices=ITEM_TYPES, default='Purchased')
    units_of_measure = models.ForeignKey(UnitOfMeasure, on_delete=models.CASCADE, related_name='products', default='')
     
    # Optional fields
    image_file = models.ImageField(upload_to='product_images/', blank=True, null=True)
    item_status = models.CharField(max_length=50, choices=ITEM_STATUS, default='Active')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    
    # @property
    # def is_low_stock(self):
    #     return self.stock_quantity < 10  # Adjust threshold as needed

class InventoryTransaction(models.Model):
    TRANSACTION_TYPE_CHOICES = [
        ('IN', 'Stock In'),
        ('OUT', 'Stock Out'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=3, choices=TRANSACTION_TYPE_CHOICES)
    quantity = models.PositiveIntegerField()
    transaction_date = models.DateTimeField(auto_now_add=True)
    remarks = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.transaction_type} - {self.product.name} ({self.quantity})"


class QuotationRequest(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='quotation_requests')
    customer_reference = models.CharField(
        max_length=200, unique=True, blank=True, null=True,
        help_text="Automatically generated unique reference for the customer"
    )
    quotation_number = models.CharField(
        max_length=50, unique=True, blank=True,
        help_text="Automatically generated unique identifier for the quotation"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(
        max_length=20,
        choices=[('Pending', 'Pending'), ('Approved', 'Approved'), ('Rejected', 'Rejected')],
        default='Pending'
    )
    payment_terms = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Payment terms (e.g., 'Net 30', 'COD', etc.)"
    )
    valid_until = models.DateField(
        blank=True,
        null=True,
        help_text="Date until which the quotation is valid"
    )
    remarks = models.TextField(blank=True, null=True, help_text="Additional details or notes for the quotation request")

    def save(self, *args, **kwargs):
        # Generate unique customer_reference if not already set
        if not self.customer_reference:
            self.customer_reference = f"CR-{uuid.uuid4().hex[:8].upper()}"

        # Generate unique quotation_number if not already set
        if not self.quotation_number:
            self.quotation_number = f"Q-{date.today().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"

        # Set default validity (30 days from creation) if not provided
        if not self.valid_until:
            self.valid_until = self.created_at.date() + timedelta(days=30)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Quotation #{self.quotation_number} by {self.customer.first_name}"


class QuotationItem(models.Model):
    quotation_request = models.ForeignKey(QuotationRequest, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='quotation_items')
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True,
        help_text="Price at the time of quotation"
    )
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        # Calculate subtotal based on unit price and quantity
        if self.unit_price and self.quantity:
            self.subtotal = self.unit_price * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.quantity} x {self.product.name} for Quotation #{self.quotation_request.quotation_number}"




# class QuotationRequest(models.Model):
#     customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="quotations")
#     product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="quotations")
#     quantity = models.IntegerField()
#     request_date = models.DateTimeField(auto_now_add=True)
#     status = models.CharField(
#         max_length=50, 
#         choices=[('Pending', 'Pending'), ('Approved', 'Approved'), ('Rejected', 'Rejected')],
#         default='Pending'
#     )

#     def __str__(self):
#         return f"Quotation by {self.customer} for {self.product}"


# class Payment(models.Model):
#     customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="payments")
#     amount = models.DecimalField(max_digits=10, decimal_places=2)
#     due_date = models.DateField()
#     status = models.CharField(
#         max_length=50, 
#         choices=[('Pending', 'Pending'), ('Paid', 'Paid')],
#         default='Pending'
#     )
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"Payment by {self.customer} - {self.status}"