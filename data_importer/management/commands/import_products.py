from django.core.management.base import BaseCommand
from products.models import Product, Category, Supplier, UnitOfMeasure
import json

class Command(BaseCommand):
    help = "Import products from a JSON file"

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help="Path to the JSON file")

    def handle(self, *args, **kwargs):
        file_path = kwargs['file_path']
        try:
            with open(file_path, 'r') as file:
                data = json.load(file)
                for product_data in data:
                    try:
                        category = Category.objects.get(pk=product_data['category_id'])
                        supplier = Supplier.objects.get(pk=product_data['supplier_id'])
                        units_of_measure = UnitOfMeasure.objects.get(pk=product_data['units_of_measure_id'])

                        Product.objects.create(
                            name=product_data['name'],
                            description=product_data['description'],
                            opex_price=product_data['opex_price'],
                            seller_price=product_data['seller_price'],
                            retailer_price=product_data['retailer_price'],
                            regular_price=product_data['regular_price'],
                            stock_quantity=product_data['stock_quantity'],
                            reorder_level=product_data['reorder_level'],
                            item_tax_type=product_data['item_tax_type'],
                            item_type=product_data['item_type'],
                            item_status=product_data['item_status'],
                            category=category,
                            supplier=supplier,
                            units_of_measure=units_of_measure,
                        )
                    except Category.DoesNotExist:
                        self.stderr.write(self.style.ERROR(f"Category ID {product_data['category']} does not exist."))
                    except Supplier.DoesNotExist:
                        self.stderr.write(self.style.ERROR(f"Supplier ID {product_data['supplier']} does not exist."))
                    except UnitOfMeasure.DoesNotExist:
                        self.stderr.write(self.style.ERROR(f"UnitOfMeasure ID {product_data['units_of_measure']} does not exist."))

                self.stdout.write(self.style.SUCCESS("Products imported successfully."))
        except FileNotFoundError:
            self.stderr.write(self.style.ERROR(f"File not found: {file_path}"))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"An error occurred: {e}"))
