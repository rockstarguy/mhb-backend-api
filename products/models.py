from django.db import models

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

    # created_at = models.DateTimeField(auto_now_add=True)
    # updated_at = models.DateTimeField(auto_now=True)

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


# class Customer(models.Model):
#     first_name = models.CharField(max_length=255)
#     last_name = models.CharField(max_length=255)
#     email = models.EmailField(unique=True)
#     phone = models.CharField(max_length=15, blank=True, null=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"{self.first_name} {self.last_name}"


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