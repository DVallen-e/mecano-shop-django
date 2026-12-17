
import os
import logging
from io import BytesIO

from PIL import Image, ImageOps

from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver

from .models import Product


logger = logging.getLogger(__name__)


def delete_cloudinary_image(storage, image_name):
    """Delete an image from the configured Cloudinary storage."""
    if not image_name:
        return

    try:
        storage.delete(image_name)
        logger.info("Deleted Cloudinary image: %s", image_name)
    except Exception:
        logger.exception(
            "Failed to delete Cloudinary image: %s",
            image_name
        )


# ==========================================
# CONVERT NEW IMAGES TO WEBP
# ==========================================

@receiver(pre_save, sender=Product)
def process_product_image(sender, instance, update_fields=None, **kwargs):

    if update_fields is not None and "image" not in update_fields:
        return

    # Remember old image before replacing it
    instance._old_image_name = None
    instance._old_image_storage = None

    if instance.pk:
        old_product = (
            Product.objects
            .filter(pk=instance.pk)
            .first()
        )

        if old_product and old_product.image:
            instance._old_image_name = old_product.image.name
            instance._old_image_storage = old_product.image.storage

    if not instance.image:
        return

    # Do not convert an image already stored in Cloudinary
    if instance.image._committed:
        return

    uploaded_file = instance.image.file
    uploaded_file.seek(0)

    try:
        image = Image.open(uploaded_file)
        image.load()

        image = ImageOps.exif_transpose(image)

        # Preserve transparency
        if "A" in image.getbands():
            image = image.convert("RGBA")
        else:
            image = image.convert("RGB")

        output = BytesIO()

        image.save(
            output,
            format="WEBP",
            quality=85,
            method=6
        )

        original_name = os.path.splitext(
            os.path.basename(instance.image.name)
        )[0]

        instance.image = ContentFile(
            output.getvalue(),
            name=f"{original_name}.webp"
        )

    except Exception as error:
        raise ValueError(
            f"Erreur lors de la conversion WebP: {error}"
        )


# ==========================================
# DELETE OLD IMAGE AFTER REPLACEMENT
# ==========================================

@receiver(post_save, sender=Product)
def delete_replaced_product_image(sender, instance, **kwargs):

    old_name = getattr(instance, "_old_image_name", None)
    old_storage = getattr(instance, "_old_image_storage", None)

    if not old_name or not old_storage:
        return

    new_name = instance.image.name if instance.image else None

    if old_name != new_name:
        transaction.on_commit(
            lambda: delete_cloudinary_image(
                old_storage,
                old_name
            )
        )


# ==========================================
# DELETE IMAGE WHEN PRODUCT IS DELETED
# ==========================================

@receiver(post_delete, sender=Product)
def delete_product_image(sender, instance, **kwargs):

    if not instance.image:
        return

    image_name = instance.image.name
    storage = instance.image.storage

    if image_name:
        transaction.on_commit(
            lambda: delete_cloudinary_image(
                storage,
                image_name
            )
        )
