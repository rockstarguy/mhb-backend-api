from rest_framework import serializers
from .models import *

# Serializer for Product model
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

# Serializer for Category model
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


# Serializer for Supplier model
class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'


# Serializer for UnitOfMeasure model
class UnitOfMeasureSerializer(serializers.ModelSerializer):
    class Meta:
        model = UnitOfMeasure
        fields = '__all__'


class LowStockProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'
        depth = 1 

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'

class QuotationItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)  # Include full product details
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source='product', write_only=True
    )

    class Meta:
        model = QuotationItem
        # fields = ['id', 'product', 'product_id', 'quantity', 'unit_price', 'subtotal']
        fields = ['id', 'quotation_request', 'product', 'product_id', 'quantity', 'unit_price', 'subtotal']
        read_only_fields = ['subtotal']  # Prevent users from setting subtotal manually

    # Customizing the validation for subtotal calculation
    def validate(self, data):
        if data['quantity'] <= 0:
            raise serializers.ValidationError("Quantity must be greater than zero.")
        if data['unit_price'] is not None and data['unit_price'] < 0:
            raise serializers.ValidationError("Unit price must be positive.")
        return data


class QuotationRequestSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)  # Include customer details
    customer_id = serializers.PrimaryKeyRelatedField(
        queryset=Customer.objects.all(), source='customer', write_only=True
    )
    items = QuotationItemSerializer(many=True, read_only=True)  # Include quotation items

    total_amount = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)  # Auto-calculated


    class Meta:
        model = QuotationRequest
        fields = ['id', 'customer', 'customer_id', 'quotation_number', 'customer_reference', 'payment_terms', 'remarks', 'items', 'status', 'valid_until', 'total_amount', 'created_at', 'updated_at']


class PaymentSerializer(serializers.ModelSerializer):
    # quotation_request = QuotationRequestSerializer(read_only=True)  # Get linked quotation request details
    quotation_request = serializers.PrimaryKeyRelatedField(queryset=QuotationRequest.objects.all())

    class Meta:
        model = Payment
        fields = ['id', 'quotation_request', 'amount_paid', 'payment_method', 'payment_status', 'transaction_reference', 'payment_date']
        read_only_fields = ['transaction_reference'] 

    def create(self, validated_data):
        """Auto-generate transaction reference upon creation."""
        if 'transaction_reference' not in validated_data:
            validated_data['transaction_reference'] = f"PAY-{uuid.uuid4().hex[:12].upper()}"
        return super().create(validated_data)
    

class ProofOfPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProofOfPayment
        fields = '__all__'
        
class NotesSerializer(serializers.ModelSerializer):
    user_name = serializers.ReadOnlyField(source='user.username')  # Display the user’s name

    class Meta:
        model = Notes
        fields = ['id', 'payment', 'user', 'user_name', 'message', 'created_at']
        read_only_fields = ['id', 'created_at']


#########################################
###### Customer Serializer ##############
#########################################

class ProductCustomerListSerializer(serializers.ModelSerializer):
    category_name = serializers.SerializerMethodField()
    supplier_name = serializers.SerializerMethodField()
    unit_of_measure_name = serializers.SerializerMethodField()  # Ensure this matches the correct field

    class Meta:
        model = Product
        exclude = ['opex_price', 'retailer_price', 'regular_price']

    def get_category_name(self, obj):
        return obj.category.name if obj.category else None

    def get_supplier_name(self, obj):
        return obj.supplier.name if obj.supplier else None

    def get_unit_of_measure_name(self, obj):
        return obj.units_of_measure.name if obj.units_of_measure else None  # Correct field name


class QuotationRequestStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuotationRequest
        fields = ['status']

    def validate_status(self, value):
        if value != 'Submitted':
            raise serializers.ValidationError("The status must be set to 'Submitted'.")
        return value

    def update(self, instance, validated_data):
        instance.status = 'Submitted'  # Force status to "Submitted"
        instance.save(update_fields=['status'])
        return instance



class QuotationItemByRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuotationItem
        fields = '__all__'  # Include all fields from the model


# class QuotationItemSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = QuotationItem
#         fields = '__all__' # ['id', 'quotation_request', 'product', 'quantity', 'unit_price', 'subtotal']
#         read_only_fields = ['id', 'subtotal']  # `subtotal` is calculated, so it's read-only

#     def validate(self, data):
#         """
#         Custom validation for QuotationItem.
#         """
#         if data['quantity'] <= 0:
#             raise serializers.ValidationError({'quantity': 'Quantity must be greater than 0.'})
#         if data['unit_price'] <= 0:
#             raise serializers.ValidationError({'unit_price': 'Unit price must be greater than 0.'})
#         return data


# class QuotationRequestSerializer(serializers.ModelSerializer):
#     # Nesting the QuotationItemSerializer
#     quotation_items = serializers.ListSerializer(
#         child=QuotationItemSerializer(),
#         write_only=True,  # Prevent nested items from appearing in the read response
#     )
#     customer_reference = serializers.CharField(read_only=True)  # Auto-generated
#     quotation_number = serializers.CharField(read_only=True)    # Auto-generated

#     class Meta:
#         model = QuotationRequest
#         fields = [
#             'id',
#             'customer',
#             'customer_reference',
#             'quotation_number',
#             'payment_terms',
#             'valid_until',
#             'remarks',
#             'status',
#             'created_at',
#             'updated_at',
#             'quotation_items',  # Nested field
#         ]
#         read_only_fields = ['id', 'customer_reference', 'quotation_number', 'created_at', 'updated_at']

#     def create(self, validated_data):
#         """
#         Custom creation method to handle QuotationRequest and associated QuotationItems.
#         """
#         quotation_items_data = validated_data.pop('quotation_items', [])  # Extract nested items
#         quotation_request = QuotationRequest.objects.create(**validated_data)

#         # Create associated QuotationItems
#         for item_data in quotation_items_data:
#             QuotationItem.objects.create(quotation_request=quotation_request, **item_data)

#         return quotation_request

#     def to_representation(self, instance):
#         """
#         Custom representation to include nested QuotationItems in the response.
#         """
#         representation = super().to_representation(instance)
#         representation['quotation_items'] = QuotationItemSerializer(instance.items.all(), many=True).data
#         return representation
