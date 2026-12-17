
import os
import django
import unicodedata

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.settings")
django.setup()

from django.db import transaction
from shop.models import Product, Tag


CATEGORY_RULES = {
    "Direction": [
        "rotule de direction",
        "rotule axiale",
        "tige d'attache intérieure",
        "extrémité de la tige de rail",
    ],
    "Suspension": [
        "bras de suspension",
        "biellette de barre stabilisatrice",
        "lien de barre anti-roulis",
        "bashe de bras de suspension",
    ],
    "Rotules": [
        "joint à bille",
        "rotule de suspension",
    ],
    "Freinage": [
        "disque de frein",
        "plaquette de frein",
        "étrier de frein",
        "tambour de frein",
    ],
    "Amortisseurs": [
        "amortisseur",
        "jambe de force",
    ],
    "Filtration": [
        "filtre à huile",
        "filtre à air",
        "filtre à carburant",
        "filtre habitacle",
    ],
    "Moteur": [
        "courroie de distribution",
        "pompe à eau",
        "joint de culasse",
    ],
    "Transmission": [
        "embrayage",
        "cardan",
        "arbre de transmission",
    ],
}


def normalize(text):
    text = unicodedata.normalize("NFD", text.lower())
    return "".join(
        c for c in text
        if unicodedata.category(c) != "Mn"
    )


summary = {}
assigned = 0
unclassified = 0

with transaction.atomic():

    for product in Product.objects.all():

        text = normalize(
            f"{product.name} {product.description}"
        )

        matched = []

        for category, keywords in CATEGORY_RULES.items():
            if any(normalize(k) in text for k in keywords):
                matched.append(category)

        if not matched:
            unclassified += 1
            continue

        for category_name in matched:

            tag, _ = Tag.objects.get_or_create(
                text=category_name
            )

            product.tags.add(tag)

            summary[category_name] = (
                summary.get(category_name, 0) + 1
            )

        assigned += 1


print("\n========== TERMINÉ ==========")
print("Total:", Product.objects.count())
print("Produits classés:", assigned)
print("Produits non classés:", unclassified)

for category, count in summary.items():
    print(f"{category}: {count} produits")
