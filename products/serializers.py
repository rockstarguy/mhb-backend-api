import csv
import io
import pandas as pd
import html
from openpyxl import load_workbook  # For reading Excel files
from io import BytesIO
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
        fields = ['id', 'quotation_request', 'amount_paid', 'payment_method', 'total_quantity', 'payment_status', 'transaction_reference', 'payment_date']
        read_only_fields = ['transaction_reference'] 

    def create(self, validated_data):
        """Auto-generate transaction reference upon creation."""
        if 'transaction_reference' not in validated_data:
            validated_data['transaction_reference'] = f"PAY-{uuid.uuid4().hex[:12].upper()}"
        return super().create(validated_data)
    

class PaymentReviewSerializer(serializers.ModelSerializer):
    quotation_request = QuotationRequestSerializer()  # Nested serializer to include QuotationRequest details

    class Meta:
        model = Payment
        fields = '__all__' 


class PaymentSearchPaymentDateSerializer(serializers.ModelSerializer):
    quotation_request = QuotationRequestSerializer()
    
    class Meta:
        model = Payment
        fields = '__all__'  # Include all fields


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


class BulkProductUploadSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self, value):
        """Ensure the uploaded file is a valid Excel file."""
        if not value.name.endswith('.xlsx'):
            raise serializers.ValidationError("Only Excel (.xlsx) files are allowed.")
        return value

    def create(self, validated_data):
        file = validated_data['file']

        # Load the Excel file into Pandas
        in_memory_file = BytesIO(file.read())  # Convert Django file to BytesIO
        df = pd.read_excel(in_memory_file, dtype=str)  # Read as strings to avoid NaN issues

        errors = []  # Store errors to return if something goes wrong

        for index, row in df.iterrows():
            try:
                product_code = str(row.get('product_code', '')).strip()
                product_name = html.unescape(str(row.get('product_name', ''))).strip()
                description = html.unescape(str(row.get('description', ''))).strip()
                category_name = str(row.get('category', '')).strip()
                supplier_name = str(row.get('supplier', '')).strip()
                unit_abbreviation = str(row.get('units_of_measure', '')).strip()
                item_tax_type = str(row.get('item_tax_type', 'Regular')).strip()
                item_type = str(row.get('item_type', 'Purchased')).strip()
                item_status = str(row.get('item_status', 'Active')).strip()

                # Convert numeric fields safely
                supplier_price = float(row.get('supplier_price', 0) or 0)
                wholesale_price = float(row.get('wholesale_price', 0) or 0)
                wholesale_exc_price = float(row.get('wholesale_exc_price', 0) or 0)
                srp_price = float(row.get('srp_price', 0) or 0)
                stock_quantity = int(row.get('stock_quantity', 0) or 0)
                reorder_level = int(row.get('reorder_level', 0) or 0)

                product_expiration = row.get('product_expiration', None)
                batch_lot_number = row.get('batch_lot_number', None)

                # Ensure Category exists
                try:
                    category = Category.objects.get(name=category_name)
                except Category.DoesNotExist:
                    errors.append(f"Row {index + 1}: Category '{category_name}' not found.")
                    continue  # Skip this row

                # Ensure Supplier exists
                try:
                    supplier = Supplier.objects.get(name=supplier_name)
                except Supplier.DoesNotExist:
                    errors.append(f"Row {index + 1}: Supplier '{supplier_name}' not found.")
                    continue

                # Ensure Unit of Measure exists (using abbreviation)
                try:
                    unit_of_measure = UnitOfMeasure.objects.get(abbreviation=unit_abbreviation)
                except UnitOfMeasure.DoesNotExist:
                    errors.append(f"Row {index + 1}: Unit of Measure abbreviation '{unit_abbreviation}' not found.")
                    continue

                # Update or create product
                product, created = Product.objects.update_or_create(
                    product_code=product_code,
                    defaults={
                        "name": product_name,
                        "description": description,
                        "category": category,
                        "supplier": supplier,
                        "supplier_price": supplier_price,
                        "wholesale_price": wholesale_price,
                        "wholesale_exc_price": wholesale_exc_price,
                        "srp_price": srp_price,
                        "stock_quantity": stock_quantity,
                        "reorder_level": reorder_level,
                        "product_expiration": product_expiration,
                        "batch_lot_number": batch_lot_number,
                        "item_tax_type": item_tax_type,
                        "item_type": item_type,
                        "units_of_measure": unit_of_measure,
                        "item_status": item_status,
                    }
                )

            except Exception as e:
                errors.append(f"Row {index + 1}: {str(e)}")

        if errors:
            return {"errors": errors}
        return {"message": "File uploaded successfully!"}
    

class OrderTrackingSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderTracking
        fields = '__all__'

#########################################
###### Customer Serializer ##############
#########################################

class ProductCustomerListSerializer(serializers.ModelSerializer):
    category_name = serializers.SerializerMethodField()
    supplier_name = serializers.SerializerMethodField()
    unit_of_measure_name = serializers.SerializerMethodField()  # Ensure this matches the correct field

    class Meta:
        model = Product
        exclude = ['opex_price', 'supplier_price', 'srp_price']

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
