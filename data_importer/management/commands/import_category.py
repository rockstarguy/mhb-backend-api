from django.core.management.base import BaseCommand
import json
from products.models import Category  # Replace 'your_app' with your actual app name

class Command(BaseCommand):
    help = "Import categories from a JSON file"

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help="Path to the JSON file")

    def handle(self, *args, **kwargs):
        file_path = kwargs['file_path']
        try:
            with open(file_path, 'r') as file:
                data = json.load(file)
                required_keys = {"name", "description"}
                
                for category_data in data:
                    category_data = {k.lower(): v for k, v in category_data.items()}  # Normalize keys to lowercase
                    
                    if not required_keys.issubset(category_data.keys()):
                        self.stderr.write(self.style.ERROR(f"Missing required keys in data: {category_data}"))
                        continue

                    category, created = Category.objects.get_or_create(
                        name=category_data["name"],
                        defaults={"description": category_data["description"]}
                    )
                    if created:
                        self.stdout.write(self.style.SUCCESS(f"Added new category: {category_data['name']}"))
                    else:
                        self.stdout.write(self.style.WARNING(f"Category already exists: {category_data['name']}"))

            self.stdout.write(self.style.SUCCESS("Categories imported successfully."))
        except FileNotFoundError:
            self.stderr.write(self.style.ERROR(f"File not found: {file_path}"))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"An error occurred: {e}"))
