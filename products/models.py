import os
import uuid
from django.db import transaction
from django.db.models import Sum
from datetime import timedelta, date
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.contrib.auth.models import User  # User handles customer accounts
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
    supplier_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,)
    wholesale_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,)
    wholesale_exc_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,)
    srp_price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.PositiveIntegerField()
    reorder_level = models.PositiveIntegerField(help_text="Quantity at which the product needs to be reordered.")
    product_expiration = models.CharField(max_length=50, null=True, blank=True)
    batch_lot_number = models.CharField(max_length=50, null=True, blank=True)
    
    # Mandatory for product creation
    item_tax_type = models.CharField(max_length=50, choices=ITEM_TAX_TYPES, default='Regular')
    item_type = models.CharField(max_length=50, choices=ITEM_TYPES, default='Purchased')
    units_of_measure = models.ForeignKey(UnitOfMeasure, on_delete=models.CASCADE, related_name='products', default='')
     
    # Optional fields
    image_file = models.ImageField(upload_to='product_images/', blank=True, null=True)
    item_status = models.CharField(max_length=50, choices=ITEM_STATUS, default='Active')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # New Field: 12-Character Unique Product Code
    product_code = models.CharField(max_length=16, unique=True, blank=True, null=True, editable=False)
    fda_cpr = models.CharField(max_length=25, blank=True, null=True, editable=False)

    # def save(self, *args, **kwargs):
    #     """Generate a 6-character unique product code before saving."""
    #     if not self.product_code:
    #         self.product_code = self.generate_product_code()
    #     super().save(*args, **kwargs)

    # def generate_product_code(self):
    #     """Generate a unique 6-character product code."""
    #     return uuid.uuid4().hex[:6].upper()  # Generates a random 6-character string

    def __str__(self):
        return f"{self.name} ({self.product_code})"
    
    # def __str__(self):
    #     return self.name
    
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
        choices=[('Pending', 'Pending'), ('Submitted', 'Submitted'), ('Approved', 'Approved'), ('Completed', 'Completed'), ('Rejected', 'Rejected')],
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

    # ✅ NEW FIELD: Automatically stores the total quotation amount
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00, editable=False)

    def save(self, *args, **kwargs):
        if not self.customer_reference:
            self.customer_reference = f"CR-{uuid.uuid4().hex[:8].upper()}"
        if not self.quotation_number:
            self.quotation_number = f"Q-{date.today().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
        if not self.valid_until:
            self.valid_until = self.created_at.date() + timedelta(days=30)

        super().save(*args, **kwargs)  # Save first to get ID before calculating total amount

        # ✅ Calculate the total amount
        self.total_amount = self.items.aggregate(Sum('subtotal'))['subtotal__sum'] or 0.00
        super().save(update_fields=['total_amount'])  # Save the updated total amount

    def __str__(self):
        return f"Quotation #{self.quotation_number} - {self.customer.first_name} (₱{self.total_amount})"


    

class QuotationItem(models.Model):
    quotation_request = models.ForeignKey(QuotationRequest, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='quotation_items')
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True,
        help_text="Price at the time of quotation"
    )
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, editable=False, default=0.00)

    def save(self, *args, **kwargs):
        # Calculate subtotal based on unit price and quantity
        if self.unit_price and self.quantity:
            self.subtotal = self.unit_price * self.quantity
        super().save(*args, **kwargs)

        # ✅ Update the total amount in QuotationRequest when adding/updating QuotationItem
        self.quotation_request.total_amount = self.quotation_request.items.aggregate(Sum('subtotal'))['subtotal__sum'] or 0.00
        self.quotation_request.save(update_fields=['total_amount'])

        # ✅ Update the total quantity in Payment model
        total_quantity = self.quotation_request.items.aggregate(Sum('quantity'))['quantity__sum'] or 0
        Payment.objects.filter(quotation_request=self.quotation_request).update(total_quantity=total_quantity)

    def __str__(self):
        return f"{self.quantity} x {self.product.name} - ₱{self.subtotal} for Quotation #{self.quotation_request.quotation_number}"


class Payment(models.Model):
    class PaymentStatus(models.TextChoices):
        PENDING = 'Pending', _('Pending')
        REVIEWING = 'Reviewing', _('Reviewing')
        COMPLETED = 'Completed', _('Completed')
        FAILED = 'Failed', _('Failed')
        REFUNDED = 'Refunded', _('Refunded')

    class PaymentMethod(models.TextChoices):
        CASH = 'Cash', _('Cash')
        GCASH = 'GCash', _('GCash')
        MAYA = 'Maya', _('Maya')
        ONLINE_BANKING = 'Online Banking', _('Online Banking')
        CREDIT_CARD = 'Credit Card', _('Credit Card')
        BANK_TRANSFER = 'Bank Transfer', _('Bank Transfer')
        PAYPAL = 'PayPal', _('PayPal')

    quotation_request = models.ForeignKey(
        'QuotationRequest', on_delete=models.CASCADE, related_name="payments"
    )
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    total_quantity = models.PositiveIntegerField(default=0, null=True, blank=True)
    payment_method = models.CharField(
        max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.CASH
    )
    transaction_reference = models.CharField(
        max_length=50, unique=True, editable=False
    )  # Auto-generated
    payment_status = models.CharField(
        max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING
    )
    payment_date = models.DateTimeField(auto_now_add=True)
    
    # New Field: Proof of Payment
    proof_of_payment = models.FileField(
        upload_to='proof_of_payment/',  # Store in 'proof_of_payment/' inside MEDIA_ROOT
        blank=True,
        null=True,
        help_text="Upload a proof of payment (receipt, transaction screenshot, etc.)"
    )

    # def save(self, *args, **kwargs):
    #     if not self.transaction_reference:
    #         self.transaction_reference = f"PAY-{uuid.uuid4().hex[:12].upper()}"  # Auto-generate reference
    #     super().save(*args, **kwargs)

    def save(self, *args, **kwargs):
        is_new = self._state.adding  # Check if it's a new record
        previous_status = None

        # Fetch the previous status if it's an update
        if not is_new:
            previous_status = Payment.objects.filter(pk=self.pk).values_list('payment_status', flat=True).first()

        if not self.transaction_reference:
            self.transaction_reference = f"PAY-{uuid.uuid4().hex[:12].upper()}"  # Auto-generate reference

        super().save(*args, **kwargs)  # Save the record first

        # Create OrderTracking entry if payment is completed
        if self.payment_status == self.PaymentStatus.COMPLETED and not hasattr(self, 'order_tracking'):
            OrderTracking.objects.create(payment=self)

        # ✅ Deduct stock when payment is marked as 'Completed'
        if self.payment_status == self.PaymentStatus.COMPLETED and previous_status != self.PaymentStatus.COMPLETED:
            with transaction.atomic():  # Ensures all or nothing update
                for item in self.quotation_request.items.all():
                    product = item.product
                    
                    if product.stock_quantity >= item.quantity:
                        product.stock_quantity -= item.quantity
                        product.save()
                        
                        # ✅ Log the transaction
                        InventoryTransaction.objects.create(
                            product=product,
                            transaction_type='OUT',
                            quantity=item.quantity,
                            remarks=f"Stock deducted for Payment {self.transaction_reference}"
                        )
                    else:
                        raise ValueError(f"Not enough stock for {product.name}")

    def __str__(self):
        return f"Payment {self.transaction_reference} - {self.quotation_request.id} - {self.amount_paid}"


def proof_of_payment_upload_path(instance, filename):
    """Generate the directory path where the proof of payment image will be stored."""
    return os.path.join(f'proof_of_payment/payment_{instance.payment.id}', filename)


class ProofOfPayment(models.Model):
    payment = models.ForeignKey('Payment', on_delete=models.CASCADE, related_name='proofs')
    image = models.ImageField(upload_to=proof_of_payment_upload_path, null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Proof of Payment for Payment ID: {self.payment.id}'


class Notes(models.Model):
    """
    Model for adding notes/comments between admin and customers for payments.
    """
    payment = models.ForeignKey(
        Payment, on_delete=models.CASCADE, related_name="notes"
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, help_text="User who posted the note"
    )
    message = models.TextField(help_text="Note message")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Note by {self.user.username} on Payment {self.payment.transaction_reference}"
    

class OrderTracking(models.Model):
    class OrderStatus(models.TextChoices):
        PREPARING = 'Preparing', _('Preparing')
        READY_FOR_DELIVERY = 'Ready for Delivery', _('Ready for Delivery')
        SHIPPING = 'Shipping', _('Shipping')
        PICKUP = 'Pickup', _('Pickup')

    class ShippingProvider(models.TextChoices):
        LBC = 'LBC', _('LBC')
        JNT = 'JNT', _('JNT')
        LALAMOVE = 'Lalamove', _('Lalamove')
        JRS = 'JRS', _('JRS')

    payment = models.OneToOneField(
        'Payment', on_delete=models.CASCADE, related_name="order_tracking"
    )
    status = models.CharField(
        max_length=20, choices=OrderStatus.choices, default=OrderStatus.PREPARING
    )
    shipping_provider = models.CharField(
        max_length=10, choices=ShippingProvider.choices, blank=True, null=True
    )
    tracking_number = models.CharField(
        max_length=50, blank=True, null=True, help_text="Tracking number for shipping providers"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Ensure tracking number is required when shipping
        if self.status == self.OrderStatus.SHIPPING and not self.tracking_number:
            raise ValueError("Tracking number is required when status is 'Shipping'.")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order {self.id} - Status: {self.status}"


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
