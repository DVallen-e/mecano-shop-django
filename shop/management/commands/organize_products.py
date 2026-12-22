
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.db import transaction

import unicodedata
import re

from shop.models import Category, Product


# Dynamic classification dictionary.
# Add new product types here as your catalog grows.

RULES = {

    # ==========================================
    # MOTEUR
    # ==========================================
    "moteur": [

        ("Kit de courroie de distribution + pompe à eau", 220, [
            "kit courroie distribution pompe a eau",
            "kit distribution pompe a eau",
            "kit distribution avec pompe a eau",
            "timing belt water pump kit",
        ]),

        ("Kit de courroie de distribution", 215, [
            "kit courroie distribution",
            "kit de distribution",
            "kit distribution",
            "timing belt kit",
            "timing belt set",
        ]),

        ("Courroie de distribution", 210, [
            "courroie de distribution",
            "timing belt",
        ]),

        ("Galet tendeur de distribution", 205, [
            "galet tendeur distribution",
            "galet tendeur de distribution",
            "timing belt tensioner",
        ]),

        ("Galet enrouleur de distribution", 204, [
            "galet enrouleur distribution",
            "galet enrouleur de distribution",
            "timing belt idler",
        ]),

        ("Pompe à eau", 203, [
            "pompe a eau",
            "water pump",
            "engine water pump",
            "pompe a eau",
             "pompe a l eau",
            "pompe a l,eau",
            "engine water pump",
        ]),

        ("Kit de courroie d'accessoire", 202, [
            "kit courroie accessoire",
            "kit courroie accessoires",
            "accessory belt kit",
            "serpentine belt kit",
            "kit de courroie d accessoires",
            "kit de courroie d accessoires avec galet tendeur",
            "kit de courroie d accessoires avec galets tendeurs",
            "dayco kpv",
        ]),

        ("Courroie d'accessoire", 201, [
            "courroie accessoire",
            "courroie d accessoire",
            "serpentine belt",
            "accessory belt",
        ]),

        ("Galet tendeur d'accessoire", 200, [
            "galet tendeur accessoire",
            "galet tendeur courroie accessoire",
            "accessory belt tensioner",
        ]),

        ("Galet enrouleur d'accessoire", 199, [
            "galet enrouleur accessoire",
            "accessory belt idler",
        ]),
            ("Turbocompresseur", 181, [
                "turbocompresseur",
                "turbo compresseur",
                "turbocharger",
                "turbo",
            ]),
        ("Poulie damper", 198, [
            "poulie damper",
            "poulie vilebrequin",
            "crankshaft pulley",
        ]),

        ("Injecteur", 197, [
            "injecteur",
            "injecteurs",
            "fuel injector",
            "diesel injector",
        ]),

        ("Rampe d'injection", 196, [
            "rampe injection",
            "common rail",
            "fuel rail",
        ]),

        ("Pompe à injection", 195, [
            "pompe injection",
            "pompe a injection",
            "injection pump",
        ]),

        ("Bougie de préchauffage", 194, [
            "bougie prechauffage",
            "bougie de prechauffage",
            "glow plug",
        ]),

        ("Bougie d'allumage", 193, [
            "bougie allumage",
            "bougie d allumage",
            "spark plug",
        ]),

        ("Bobine d'allumage", 192, [
            "bobine allumage",
            "bobine d allumage",
            "ignition coil",
        ]),

        ("Segment de piston", 191, [
            "segment piston",
            "segments piston",
            "piston ring",
        ]),

        ("Joint de culasse", 190, [
            "joint culasse",
            "head gasket",
        ]),

        ("Culasse", 189, [
            "culasse",
            "cylinder head",
        ]),

        ("Soupape moteur", 188, [
            "soupape admission",
            "soupape echappement",
            "engine valve",
        ]),

        ("Arbre à cames", 187, [
            "arbre a cames",
            "camshaft",
        ]),

        ("Vilebrequin", 186, [
            "vilebrequin",
            "crankshaft",
        ]),

        ("Support moteur", 185, [
            "support moteur",
            "silent bloc moteur",
            "engine mount",
        ]),

        ("Carter d'huile", 184, [
            "carter huile",
            "carter d huile",
            "oil sump",
            "oil pan",
        ]),
    ],

    # ==========================================
    # FREINAGE
    # ==========================================
    "freinage": [
   
          ("Jeu de plaquettes de frein avant", 220, [
       "jeu de plaquettes de frein avant",
       "jeu de 4 plaquettes de frein avant",
       "jeu de plaquettes avant",
       "plaquettes de frein avant",
       "plaquette de frein avant",
       "front brake pad set",
       "front brake pads",
       "delphi jeu de plaquette avant",
   ]),
   
   ("Jeu de plaquettes de frein arrière", 219, [
       "jeu de plaquettes de frein arrière",
       "jeu de 4 plaquettes de frein arrière",
       "jeu de plaquettes arrière",
       "plaquettes de frein arrière",
       "plaquette de frein arrière",
       "rear brake pad set",
       "rear brake pads",
   ]),
           ("Plaquettes de frein", 218, [
               "plaquettes de frein",
               "plaquette de frein",
               "brake pads",
               "brake pad",
           ]),
   
           ("Jeu de disques de frein avant", 217, [
               "jeu de disques frein avant",
               "disques frein avant",
               "front brake discs",
           ]),
   
           ("Jeu de disques de frein arrière", 216, [
               "jeu de disques frein arriere",
               "disques frein arriere",
               "rear brake discs",
           ]),
            ("Kit de soufflet de direction", 202, [
                "kit de soufflet de direction",
                "soufflet de direction",
                "soufflet cremaillere",
                "soufflet de cremaillere",
                "steering rack boot kit",
                "steering rack gaiter",
            ]),
           ("Disque de frein", 215, [
               "disque de frein",
               "disques de frein",
               "brake disc",
               "brake rotor",
           ]),
           ("Étrier de frein", 214, [
               "etrier de frein",
               "etrier frein",
               "brake caliper",
           ]),
   
           ("Kit de freins à tambour", 213, [
               "kit frein tambour",
               "kit de freins a tambours",
               "drum brake kit",
           ]),
   
           ("Tambour de frein", 212, [
               "tambour de frein",
               "brake drum",
           ]),
   
           ("Cylindre de roue", 211, [
               "cylindre de roue",
               "wheel cylinder",
           ]),
   
           ("Maître-cylindre de frein", 210, [
               "maitre cylindre frein",
               "maitre cylindre de frein",
               "maitre cylindre tandem",
               "master cylinder brake",
               "brake master cylinder",
           ]),
   
           ("Flexible de frein", 209, [
               "flexible de frein",
               "durite de frein",
               "brake hose",
           ]),
   
           ("Contacteur de frein", 208, [
               "contacteur de frein",
               "brake light switch",
           ]),
   
           ("Capteur d'usure des plaquettes", 207, [
               "capteur usure plaquette",
               "temoin usure plaquette",
               "brake pad wear sensor",
               "brake wear indicator",
           ]),
   
           ("Liquide de frein", 206, [
               "liquide de frein",
               "brake fluid",
           ]),
   
           ("Jeu de machoires de frein", 205, [
               "jeu de machoires de frein",
               "machoires de frein",
               "machoire de frein",
               "brake shoe set",
           ]),
   
           ("Kit accessoires machoires de frein", 204, [
               "kit accessoires machoire de frein",
               "kit accessoire machoire",
               "brake shoe accessory kit",
           ]),
   
           ("Kit de frein arriere", 203, [
               "kit frein arriere",
               "kit de frein arriere",
               "kit frein tambour arriere",
               "rear brake kit",
           ]),
   
           ("Kit de reparation de frein", 201, [
               "kit reparation frein",
               "repair kit brake",
           ]),
       ],
   
    # ==========================================
    # FILTRATION
    # ==========================================

"filtre": [

    ("Filtre à huile", 220, [
        "filtre a huile",
        "filtre huile moteur",
        "oil filter",
    ]),

    ("Filtre à air", 219, [
        "filtre a air",
        "air filter",
    ]),

    ("Filtre d'habitacle", 218, [
        "filtre habitacle",
        "filtre a habitacle",
        "cabin filter",
        "filtre interieur",
        "filtre d habitacle",
        "filtre a pollen",
        "filtre pollen",
        "pollen filter",
        "filtre antipollen",
        "filtre habitacle charbon actif",
        "filtre d habitacle au charbon actif",
    ]),

    ("Filtre à carburant", 216, [
        "filtre a carburant",
        "filtre gasoil",
        "filtre a gasoil",
        "filtre diesel",
        "filtre essence",
        "fuel filter",
        "diesel filter",
    ]),

    ("Filtre à particules", 215, [
        "filtre a particules",
        "filtre fap",
        "diesel particulate filter",
    ]),

    ("Filtre de boîte automatique", 214, [
        "filtre boite automatique",
        "automatic transmission filter",
    ]),

    ("Kit de filtres", 213, [
        "kit de filtres",
        "kit filtres",
        "jeu de filtres",
        "filter kit",
        "filter set",
    ]),

    ("Boîtier de filtre à air", 212, [
        "boitier filtre air",
        "boitier de filtre a air",
        "air filter housing",
    ]),

    ("Boîtier de filtre à carburant", 209, [
        "boitier filtre carburant",
        "boitier filtre gasoil",
        "boitier filtre a gasoil",
        "fuel filter housing",
    ]),
],

    # ==========================================
    # EMBRAYAGE
    # ==========================================
    "embrayage": [

        ("Kit d'embrayage et volant moteur", 220, [
            "kit embrayage volant moteur",
            "kit embrayage avec volant moteur",
            "clutch kit flywheel",
        ]),

        ("Kit d'embrayage", 219, [
            "kit embrayage",
            "clutch kit",
            "clutch set",
        ]),

        ("Volant moteur", 218, [
            "volant moteur",
            "dual mass flywheel",
            "flywheel",
        ]),

        ("Mécanisme d'embrayage", 217, [
            "mecanisme embrayage",
            "clutch pressure plate",
        ]),

        ("Disque d'embrayage", 216, [
            "disque embrayage",
            "clutch disc",
        ]),

        ("Butée d'embrayage", 215, [
            "butee embrayage",
            "clutch release bearing",
        ]),

        ("Émetteur d'embrayage", 214, [
            "emetteur embrayage",
            "clutch master cylinder",
        ]),

        ("Récepteur d'embrayage", 213, [
            "recepteur embrayage",
            "clutch slave cylinder",
        ]),
    ],

    # ==========================================
    # SUSPENSION
    # ==========================================
    "suspension": [

        ("Jeu de 2 amortisseurs avant", 220, [
            "jeu de 2 amortisseurs avant",
            "kit amortisseurs avant",
            "front shock absorbers set",
        ]),

        ("Jeu de 2 amortisseurs arrière", 219, [
            "jeu de 2 amortisseurs arriere",
            "kit amortisseurs arriere",
            "rear shock absorbers set",
        ]),

        ("Amortisseur avant", 218, [
            "amortisseur avant",
            "front shock absorber",
        ]),

        ("Amortisseur arrière", 217, [
            "amortisseur arrière",
            "rear shock absorber",
        ]),

        ("Coupelle d'amortisseur", 216, [
            "coupelle amortisseur",
            "coupelle suspension",
            "strut mount",
        ]),

        ("Ressort de suspension", 215, [
            "ressort suspension",
            "ressort de suspension",
            "ressort amortisseur",
            "coil spring",
        ]),

        ("Soufflet d'amortisseur", 214, [
            "soufflet amortisseur",
            "shock absorber boot",
        ]),

        ("Butée de suspension", 213, [
            "butee suspension",
            "butee amortisseur",
            "bump stop",
        ]),

        ("Bras de suspension", 212, [
            "bras suspension",
            "triangle suspension",
            "control arm",
            "bras de suspension",
            "suspension arm",
        ]),

        ("Silent bloc de suspension", 211, [
            "silent bloc suspension",
            "silentbloc suspension",
            "suspension bush",
            "bushing suspension",
            "coussinet de palier stabilisateur",
            "bashe de bras de suspension",
            "control arm bush",
        ]),

        ("Rotule de suspension", 210, [
            "rotule suspension",
            "ball joint suspension",
            "joint a bille",
            "joint bille suspension",
            "ball joint",
            "lower ball joint",
        ]),

        ("Barre stabilisatrice", 209, [
            "barre stabilisatrice",
            "stabilizer bar",
            "anti roll bar",
        ]),

        ("Biellette de barre stabilisatrice", 208, [
            "lien de barre anti roulis",
            "biellette stabilisatrice",
            "biellette barre stabilisatrice",
            "biellette de barre stabilisatrice",
            "stabilizer link",
            "anti roll bar link",
            "sway bar link",
            "stabilizer bar link",
        ]),

        ("Kit de réparation de suspension", 207, [
            "kit reparation suspension",
            "kit de reparation suspension",
            "kit suspension",
            "repair kit suspension",
            "kit de reparation de suspension de roue",
            "kit reparation corps essieu",
            "kit de reparation corps d essieu",
            "rear axle repair kit",
        ]),

        ("Kit de roulement de roue", 206, [
            "kit de roulement de roue",
            "kit roulement roue",
            "kit de roulements de roue",
            "kit roulements roue",
            "wheel bearing kit",
            "wheel hub bearing",
            "roulement de roue",
            "roulements de roue",
            "moyeu de roue",
            "wheel bearing",
        ]),

        ("Coupelle de suspension", 216, [
            "coupelle amortisseur",
            "coupelle de suspension",
            "coupelle suspension",
            "kit coupelle suspension",
            "strut mount",
            "suspension mount",
            "kit de reparation coupelle de suspension",
            "roulement coupelle suspension",
            "butées a billes de coupelle",
        ]),

        ("Rotule de direction", 204, [
            "rotule de direction",
            "rotule direction",
            "tie rod end",
            "outer tie rod",
            "steering tie rod end",
            "extremite de direction",
            "embout de direction",
            "sid em rotule",
            "extremite de la tige de rail",
            "xtremite de la tige de rail",
        ]),

        ("Rotule axiale", 203, [
            "rotule axiale",
            "rotule de direction axiale",
            "tige d attache interieure",
            "inner tie rod",
            "axial joint",
            "axial rod",
             "ige d attache interieure",
            "inner tie rod",

        ]),
    ],

    # ==========================================
    # TRANSMISSION
    # ==========================================
    "transmission": [

        ("Cardan", 220, [
            "cardan",
            "joint homocinetique",
            "arbre de transmission cardan",
            "demi arbre de transmission",
            "transmission shaft",
            "cv axle",
            "cv joint",
            "drive axle",
            "cardan avant",
        ]),

        ("Arbre de transmission", 219, [
            "arbre de transmission",
            "arbre transmission",
            "drive shaft",
            "propeller shaft",
        ]),

        ("Soufflet de cardan", 218, [
            "soufflet cardan",
            "soufflet de transmission",
            "cv boot",
        ]),

        ("Boîte de vitesses", 217, [
            "boite de vitesses",
            "boite vitesse",
            "gearbox",
        ]),

        ("Huile de boîte de vitesses", 216, [
            "huile boite vitesse",
            "huile boite de vitesses",
            "gearbox oil",
            "transmission oil",
        ]),

        ("Support de boîte de vitesses", 215, [
            "support boite vitesse",
            "gearbox mount",
        ]),

        ("Différentiel", 214, [
            "differentiel",
            "differential",
        ]),

        ("Kit de réparation de boîte", 213, [
            "kit reparation boite vitesse",
            "gearbox repair kit",
        ]),
    ],
}


# Explicit aliases for categories that already exist in the database under
# different names. Keys are normalized before comparison.
# Only merge entries listed here; do not merge categories just because
# their names look similar.
CATEGORY_ALIASES = {
    "filtres": {
        "Filtres à air": "Filtre à air",
        "Filtre à air moteur": "Filtre à air",
        "Filtres à huile": "Filtre à huile",
        "Filtre à pollen": "Filtre d'habitacle",
    },

    "freinage": {
        "Disques de frein": "Disque de frein",
        "Flexibles de frein": "Flexible de frein",
        "Plaquettes de frein": "Plaquettes de frein",
        "Étriers de frein": "Étrier de frein",
    },

    "moteur": {
        "Pistons": "Piston",
    },

    "suspension": {
        "Amortisseurs": "Amortisseur",
        "Coupelle de suspension": "Coupelle d'amortisseur",
    },
}
PARENT_ALIASES = {
    "moteur": "moteur",
    "freinage": "freinage",
    "filtre": "filtres",
    "filtres": "filtres",
    "embrayage": "embrayage",
    "suspension": "suspension",
    "transmission": "transmission",
    "distribution": "distribution",
    "refroidissement": "refroidissement",
}


def normalize(value):
    value = unicodedata.normalize(
        "NFKD",
        (value or "").lower()
    )

    value = "".join(
        c for c in value
        if not unicodedata.combining(c)
    )

    value = value.replace("’", "'")

    value = re.sub(r"[^a-z0-9]+", " ", value)

    return re.sub(r"\s+", " ", value).strip()


def detect_subcategory(product, rules):

    name = normalize(product.name)
    description = normalize(product.description)

    # First priority: product name
    for subcategory_name, priority, keywords in rules:

        if any(
            re.search(
                r"\b" + re.escape(normalize(keyword)) + r"\b",
                name
            )
            for keyword in keywords
        ):
            return subcategory_name

    # Second priority: description
    for subcategory_name, priority, keywords in rules:

        if any(
            re.search(
                r"\b" + re.escape(normalize(keyword)) + r"\b",
                description
            )
            for keyword in keywords
        ):
            return subcategory_name

    return None


def canonical_subcategory_name(parent_slug, subcategory_name):
    """Return the official display name for a known category alias."""
    aliases = CATEGORY_ALIASES.get(parent_slug, {})
    normalized_aliases = {
        normalize(alias): official
        for alias, official in aliases.items()
    }
    return normalized_aliases.get(
        normalize(subcategory_name),
        subcategory_name
    )


def merge_category_aliases(parent, dry_run=False, stdout=None, style=None):
    """Merge only explicitly configured aliases into their canonical category.

    Products and child categories are reassigned before the old category is
    deactivated. The old row is retained, so its history/identity is not lost.
    """
    aliases = CATEGORY_ALIASES.get(parent.slug, {})
    merged_categories = 0
    moved_products = 0

    for old_name, canonical_name in aliases.items():
        canonical_slug = f"{parent.slug}-{slugify(canonical_name)}"
        old_norm = normalize(old_name)
        canonical_norm = normalize(canonical_name)

        candidates = list(
            Category.objects.filter(parent=parent).order_by("id")
        )
        old_categories = [
            category for category in candidates
            if normalize(category.name) == old_norm
            and normalize(category.name) != canonical_norm
        ]
        if not old_categories:
            continue

        canonical = next(
            (
                category for category in candidates
                if normalize(category.name) == canonical_norm
            ),
            None
        )

        if canonical is None:
            canonical = next(
                (category for category in candidates
                 if category.slug == canonical_slug),
                None
            )

        # If the official category does not exist, reuse an old alias row.
        # This preserves its primary key and existing relations.
        if canonical is None:
            canonical = old_categories.pop(0)
            slug_owner = Category.objects.filter(
                slug=canonical_slug
            ).exclude(pk=canonical.pk).first()
            if slug_owner and slug_owner.parent_id != parent.id:
                if stdout:
                    stdout.write(
                        f"SLUG CONFLICT: {canonical_slug}; "
                        f"cannot rename category {canonical.name!r}."
                    )
                continue

            if not dry_run:
                canonical.name = canonical_name
                canonical.slug = canonical_slug
                canonical.is_active = True
                canonical.save(update_fields=["name", "slug", "is_active"])
            elif stdout:
                stdout.write(
                    f"DRY RUN: rename {canonical.name!r} -> {canonical_name!r}"
                )

        elif not dry_run and not canonical.is_active:
            canonical.is_active = True
            canonical.save(update_fields=["is_active"])

        for duplicate in old_categories:
            product_count = Product.objects.filter(category=duplicate).count()
            child_count = Category.objects.filter(parent=duplicate).count()

            if stdout:
                stdout.write(
                    f"MERGE: {duplicate.name} -> {canonical_name} "
                    f"(products: {product_count}, subcategories: {child_count})"
                )

            if not dry_run:
                with transaction.atomic():
                    moved_products += Product.objects.filter(
                        category=duplicate
                    ).update(category=canonical)
                    Category.objects.filter(parent=duplicate).update(
                        parent=canonical
                    )
                    duplicate.is_active = False
                    duplicate.save(update_fields=["is_active"])
            else:
                moved_products += product_count

            merged_categories += 1

    return merged_categories, moved_products


class Command(BaseCommand):
    help = "Reorganize products and safely merge explicitly configured duplicate categories"

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show planned changes without modifying the database.",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]

        categorized = 0
        unchanged = 0
        unknown = 0
        merged_categories = 0
        moved_products = 0

        if dry_run:
            self.stdout.write(self.style.WARNING(
                "DRY RUN: aucune modification ne sera enregistrée."
            ))

        parents = {
            category.slug: category
            for category in Category.objects.filter(parent__isnull=True)
        }

        # First, merge known legacy category names independently of product
        # classification. This also handles duplicate categories with no products.
        for parent_slug, aliases in CATEGORY_ALIASES.items():
            parent = parents.get(parent_slug)
            if not parent:
                self.stdout.write(self.style.WARNING(
                    f"PARENT NOT FOUND FOR ALIASES: {parent_slug}"
                ))
                continue

            if aliases:
                merged, moved = merge_category_aliases(
                    parent=parent,
                    dry_run=dry_run,
                    stdout=self.stdout,
                    style=self.style,
                )
                merged_categories += merged
                moved_products += moved

        products = Product.objects.select_related("category").all().order_by("id")

        for product in products:
            result = classify_product(product)

            if not result:
                unknown += 1
                self.stdout.write(self.style.WARNING(
                    f"UNKNOWN: {product.name}"
                ))
                continue

            parent_slug = PARENT_ALIASES.get(
                result["parent_slug"],
                result["parent_slug"]
            )
            parent = parents.get(parent_slug)

            if not parent:
                unknown += 1
                self.stdout.write(self.style.ERROR(
                    f"PARENT NOT FOUND: {result['parent_slug']} | {product.name}"
                ))
                continue

            subcategory_name = canonical_subcategory_name(
                parent_slug,
                result["subcategory_name"]
            )
            subcategory_slug = f"{parent.slug}-{slugify(subcategory_name)}"

            current_category = product.category
            if (
                current_category
                and current_category.parent_id == parent.id
                and normalize(current_category.name) == normalize(subcategory_name)
                and current_category.is_active
            ):
                unchanged += 1
                continue

            self.stdout.write(
                f"{product.name}\n"
                f"  -> {parent.name}\n"
                f"  -> {subcategory_name}\n"
                f"  -> Keyword: {result['keyword']}"
            )

            if dry_run:
                categorized += 1
                continue

            with transaction.atomic():

                # 1. Cautam categoria dupa numele normalizat
                # Astfel evitam diferentele de accente si scriere.
                existing_categories = Category.objects.filter(
                    parent=parent
                ).order_by("id")

                subcategory = None

                for category in existing_categories:
                    if normalize(category.name) == normalize(subcategory_name):
                        subcategory = category
                        break

                # 2. Daca nu exista dupa nume, cautam dupa slug
                if not subcategory:
                    subcategory = Category.objects.filter(
                        slug=subcategory_slug
                    ).first()

                # 3. Verificam daca slug-ul apartine altei categorii
                if subcategory and subcategory.parent_id != parent.id:
                    self.stdout.write(self.style.ERROR(
                        f"SLUG CONFLICT: {subcategory_slug} | PRODUCT: {product.name}"
                    ))
                    unknown += 1
                    continue

                # 4. Cream categoria numai daca nu exista
                if not subcategory:

                    slug_owner = Category.objects.filter(
                        slug=subcategory_slug
                    ).first()

                    if slug_owner:
                        self.stdout.write(self.style.ERROR(
                            f"SLUG ALREADY USED: {subcategory_slug} | PRODUCT: {product.name}"
                        ))
                        unknown += 1
                        continue

                    subcategory = Category.objects.create(
                        name=subcategory_name,
                        slug=subcategory_slug,
                        parent=parent,
                        is_active=True,
                    )

                    self.stdout.write(
                        f"CREATED CATEGORY: {subcategory_name}"
                    )

                # 5. Reactivam categoria daca era dezactivata
                updates = []

                if not subcategory.is_active:
                    subcategory.is_active = True
                    updates.append("is_active")

                if subcategory.name != subcategory_name:
                    subcategory.name = subcategory_name
                    updates.append("name")

                if updates:
                    subcategory.save(update_fields=updates)

                # 6. Asociem produsul cu categoria corecta
                if product.category_id != subcategory.id:
                    product.category = subcategory
                    product.save(update_fields=["category"])

            categorized += 1

        self.stdout.write("\n============================")
        self.stdout.write(self.style.SUCCESS(f"Categorized: {categorized}"))
        self.stdout.write(f"Already correct: {unchanged}")
        self.stdout.write(self.style.WARNING(f"Unknown: {unknown}"))
        self.stdout.write(f"Merged duplicate categories: {merged_categories}")
        self.stdout.write(f"Products moved during merge: {moved_products}")
        self.stdout.write("============================")

def contains_phrase(text, phrase):
    text = normalize(text)
    phrase = normalize(phrase)

    if not text or not phrase:
        return False

    pattern = r'(?<!\w)' + re.escape(phrase) + r'(?!\w)'
    return bool(re.search(pattern, text))


def classify_product(product):

    name = normalize(product.name)

    matches = []

    for parent_slug, rules in RULES.items():

        for subcategory_name, priority, keywords in rules:

            for keyword in keywords:

                if contains_phrase(name, keyword):

                    matches.append({
                        "parent_slug": parent_slug,
                        "subcategory_name": subcategory_name,
                        "priority": priority,
                        "keyword_length": len(normalize(keyword)),
                        "keyword": keyword,
                    })

    if matches:
        matches.sort(
            key=lambda item: (
                item["priority"],
                item["keyword_length"]
            ),
            reverse=True
        )

        return matches[0]

    # Secondary search: description
    description = normalize(product.description)

    matches = []

    for parent_slug, rules in RULES.items():

        for subcategory_name, priority, keywords in rules:

            for keyword in keywords:

                if contains_phrase(description, keyword):

                    matches.append({
                        "parent_slug": parent_slug,
                        "subcategory_name": subcategory_name,
                        "priority": priority,
                        "keyword_length": len(normalize(keyword)),
                        "keyword": keyword,
                    })

    if matches:
        matches.sort(
            key=lambda item: (
                item["priority"],
                item["keyword_length"]
            ),
            reverse=True
        )

        return matches[0]

    return None