
import pandas as pd
import unicodedata

from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from shop.models import Product


class Command(BaseCommand):

    help = "Import products from French Excel inventory"

    def add_arguments(self, parser):
        parser.add_argument(
            "file",
            nargs="?",
            default="imports/Produits.xlsx",
            help="Excel file path"
        )

    def normalize_column(self, value):
        value = str(value).strip().lower()
        value = value.replace("’", "'")
        value = value.replace("\n", " ")

        value = unicodedata.normalize("NFKD", value)

        value = "".join(
            c for c in value
            if not unicodedata.combining(c)
        )

        return " ".join(value.split())

    def clean_value(self, value, default=""):
        if pd.isna(value):
            return default

        return str(value).strip()

    def clean_decimal(self, value):
        if pd.isna(value):
            return Decimal("0")

        if isinstance(value, str):
            value = (
                value.strip()
                .replace("€", "")
                .replace(" ", "")
                .replace(",", ".")
            )

        try:
            return Decimal(str(value))
        except (InvalidOperation, ValueError):
            return Decimal("0")

    def clean_integer(self, value):
        if pd.isna(value):
            return 0

        try:
            return max(
                0,
                int(float(str(value).replace(",", ".")))
            )
        except (ValueError, TypeError):
            return 0

    def generate_unique_slug(self, name, reference):
        base_slug = slugify(name) or "product"
        slug = base_slug

        if Product.objects.filter(slug=slug).exclude(
            reference=reference
        ).exists():
            slug = f"{base_slug}-{slugify(reference)}"

        counter = 1

        while Product.objects.filter(slug=slug).exclude(
            reference=reference
        ).exists():
            counter += 1
            slug = f"{base_slug}-{slugify(reference)}-{counter}"

        return slug

    def handle(self, *args, **options):

        excel_file = Path(options["file"])

        if not excel_file.exists():
            raise CommandError(
                f"Excel file not found: {excel_file}"
            )

        self.stdout.write(
            self.style.WARNING(
                "\nReading Excel inventory...\n"
            )
        )

        try:
            raw_df = pd.read_excel(
                excel_file,
                header=None
            )
        except Exception as error:
            raise CommandError(
                f"Cannot read Excel: {error}"
            )

        # Detect actual header row
        header_row = None

        for index, row in raw_df.iterrows():

            values = [
                self.normalize_column(value)
                for value in row.tolist()
            ]

            has_reference = any(
                "inventaire" in value
                or value in ("reference", "reference produit")
                for value in values
            )

            has_name = any(
                value in ("nom", "name")
                for value in values
            )

            if has_reference and has_name:
                header_row = index
                break

        if header_row is None:
            self.stdout.write("\nExcel preview:")

            for index, row in raw_df.head(10).iterrows():
                self.stdout.write(
                    f"ROW {index}: {row.tolist()}"
                )

            raise CommandError(
                "Could not detect the Excel header row."
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Header detected at row {header_row + 1}"
            )
        )

        df = raw_df.iloc[header_row + 1:].copy()

        df.columns = [
            self.normalize_column(value)
            for value in raw_df.iloc[header_row].tolist()
        ]

        # French Excel -> Django fields
        column_mapping = {
            "id d'inventaire": "reference",
            "id inventaire": "reference",
            "reference": "reference",
            "nom": "name",
            "name": "name",
            "description": "description",
            "compatibiliter": "compatibility",
            "prix unitaire": "price",
            "prix": "price",
            "quantite de stock": "stock_quantity",
            "quantite en stock": "stock_quantity",
            "quantite": "stock_quantity",
        }

        df = df.rename(columns=column_mapping)

        self.stdout.write("\nDetected columns:")

        for column in df.columns:
            self.stdout.write(f" - {column}")

        required = ["reference", "name"]

        missing = [
            column for column in required
            if column not in df.columns
        ]

        if missing:
            raise CommandError(
                f"Missing columns: {missing}"
            )

        optional = {
            "description": "",
            "compatibility": "",
            "price": 0,
            "stock_quantity": 0,
        }

        for column, default in optional.items():
            if column not in df.columns:
                df[column] = default

        created_count = 0
        updated_count = 0
        skipped_count = 0
        error_count = 0

        self.stdout.write(
            self.style.WARNING(
                "\nStarting product import...\n"
            )
        )

        for index, row in df.iterrows():

            try:
                reference = self.clean_value(
                    row["reference"]
                )

                name = self.clean_value(
                    row["name"]
                )

                if not reference or not name:
                    skipped_count += 1
                    continue

                description = self.clean_value(
                    row["description"]
                )

                compatibility = self.clean_value(
                    row["compatibility"]
                )

                price = self.clean_decimal(
                    row["price"]
                )

                stock_quantity = self.clean_integer(
                    row["stock_quantity"]
                )

                if price < 0:
                    raise ValueError("Negative product price")

                with transaction.atomic():

                    product = Product.objects.filter(
                        reference=reference
                    ).first()

                    if product:
                        product.name = name
                        product.description = description
                        product.compatibility = compatibility
                        product.price = price
                        product.stock_quantity = stock_quantity

                        # Keep existing slug and image
                        product.save()

                        updated_count += 1

                        self.stdout.write(
                            self.style.WARNING(
                                f"[UPDATED] {name}"
                            )
                        )

                    else:
                        slug = self.generate_unique_slug(
                            name,
                            reference
                        )

                        Product.objects.create(
                            reference=reference,
                            name=name,
                            slug=slug,
                            description=description,
                            compatibility=compatibility,
                            price=price,
                            stock_quantity=stock_quantity,
                        )

                        created_count += 1

                        self.stdout.write(
                            self.style.SUCCESS(
                                f"[NEW] {name}"
                            )
                        )

            except Exception as error:
                error_count += 1

                self.stdout.write(
                    self.style.ERROR(
                        f"[ERROR] Excel row {index + header_row + 2}: {error}"
                    )
                )

        self.stdout.write("\n" + "=" * 40)

        self.stdout.write(
            self.style.SUCCESS(
                f"New products: {created_count}"
            )
        )

        self.stdout.write(
            self.style.WARNING(
                f"Updated products: {updated_count}"
            )
        )

        self.stdout.write(
            f"Skipped products: {skipped_count}"
        )

        self.stdout.write(
            self.style.ERROR(
                f"Errors: {error_count}"
            )
        )

        self.stdout.write("=" * 40)
