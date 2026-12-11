
import pandas as pd

from decimal import Decimal, InvalidOperation

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from shop.models import Product


class Command(BaseCommand):

    help = "Import produse din fisierul Excel"

    def add_arguments(self, parser):
        parser.add_argument(
            "file",
            type=str,
            nargs="?",
            default="imports/Produits.xlsx"
        )

    @transaction.atomic
    def handle(self, *args, **options):

        file = options["file"]

        try:
            df = pd.read_excel(
    file,
    header=3
)
        except Exception as e:
            raise CommandError(f"Nu pot citi Excel-ul: {e}")

        df.columns = df.columns.str.strip()
        self.stdout.write(str(df.columns.tolist()))
        self.stdout.write(str(df.head()))
        required_columns = [
            "ID d'inventaire",
            "Nom",
            "Description",
            "compatibiliter",
            "Prix unitaire",
            "Quantite de stock"
        ]

        missing = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing:
            raise CommandError(
                f"Lipsesc coloanele: {missing}"
            )

        created = 0
        updated = 0
        errors = []

        for index, row in df.iterrows():

            reference = (
                str(row["ID d'inventaire"]).strip()
                if pd.notna(row["ID d'inventaire"])
                else ""
            )

            name = (
                str(row["Nom"]).strip()
                if pd.notna(row["Nom"])
                else ""
            )

            if not reference or not name:
                errors.append(
                    f"Linia {index + 2}: referinta sau numele lipseste"
                )
                continue

            try:
                price = Decimal(str(row["Prix unitaire"]).replace(",", "."))

                stock = int(row["Quantite de stock"])

                if price < 0 or stock < 0:
                    raise ValueError("Pret sau stoc negativ")

                description = (
                    str(row["Description"])
                    if pd.notna(row["Description"])
                    else ""
                )

                compatibility = (
                    str(row["compatibiliter"])
                    if pd.notna(row["compatibiliter"])
                    else ""
                )

                product, is_created = Product.objects.update_or_create(
                    reference=reference,
                    defaults={
                        "name": name,
                        "slug": slugify(f"{name}-{reference}"),
                        "description": description,
                        "compatibility": compatibility,
                        "price": price,
                        "stock_quantity": stock,
                    }
                )

                if is_created:
                    created += 1
                else:
                    updated += 1

            except (ValueError, InvalidOperation, TypeError) as e:
                errors.append(
                    f"Linia {index + 2}: {e}"
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Produse noi: {created}"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Produse actualizate: {updated}"
            )
        )

        if errors:
            self.stdout.write(
                self.style.WARNING(
                    f"Erori: {len(errors)}"
                )
            )

            for error in errors[:20]:
                self.stdout.write(error)
