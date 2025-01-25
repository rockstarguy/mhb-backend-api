from django.core.management.base import BaseCommand
import json
from products.models import UnitOfMeasure  # Replace 'products' with your actual app name

class Command(BaseCommand):
    help = "Import units of measure from a JSON file"

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help="Path to the JSON file")

    def handle(self, *args, **kwargs):
        file_path = kwargs['file_path']
        try:
            with open(file_path, 'r') as file:
                data = json.load(file)
                required_keys = {"name", "description", "abbreviation"}
                
                for unit_data in data:
                    unit_data = {k.lower(): v for k, v in unit_data.items()}  # Normalize keys to lowercase
                    
                    if not required_keys.issubset(unit_data.keys()):
                        self.stderr.write(self.style.ERROR(f"Missing required keys in data: {unit_data}"))
                        continue

                    unit, created = UnitOfMeasure.objects.get_or_create(
                        name=unit_data["name"],
                        defaults={
                            "description": unit_data["description"],
                            "abbreviation": unit_data["abbreviation"]
                        }
                    )
                    if created:
                        self.stdout.write(self.style.SUCCESS(f"Added new unit of measure: {unit_data['name']}"))
                    else:
                        self.stdout.write(self.style.WARNING(f"Unit of measure already exists: {unit_data['name']}"))

            self.stdout.write(self.style.SUCCESS("Units of measure imported successfully."))
        except FileNotFoundError:
            self.stderr.write(self.style.ERROR(f"File not found: {file_path}"))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"An error occurred: {e}"))
