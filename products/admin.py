from django.contrib import admin
from .models import *

admin.site.register(Category)
admin.site.register(Supplier)
admin.site.register(Product)
admin.site.register(InventoryTransaction)
admin.site.register(UnitOfMeasure)
admin.site.register(QuotationRequest)
admin.site.register(QuotationItem)
admin.site.register(Payment)
admin.site.register(ProofOfPayment)
admin.site.register(OrderTracking)
admin.site.register(Notes)

# @admin.register(Category)
# class CategoryAdmin(admin.ModelAdmin):
#     list_display = ('name', 'description')

# @admin.register(Supplier)
# class SupplierAdmin(admin.ModelAdmin):
#     list_display = ('name', 'contact_email', 'phone_number', 'address')

# @admin.register(Product)
# class ProductAdmin(admin.ModelAdmin):
#     list_display = ('name', 'category', 'supplier', 'regular_price', 'stock_quantity', 'reorder_level')

# @admin.register(InventoryTransaction)
# class InventoryTransactionAdmin(admin.ModelAdmin):
#     list_display = ('product', 'transaction_type', 'quantity', 'transaction_date', 'remarks')
