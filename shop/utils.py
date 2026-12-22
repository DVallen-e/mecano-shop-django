
import io
from PIL import Image, ImageOps
from django.core.files.base import ContentFile


def convert_image_to_webp(uploaded_file):

    image = Image.open(uploaded_file)

    image = ImageOps.exif_transpose(image)
    image = image.convert("RGB")

    image.thumbnail(
        (1200, 1200),
        Image.Resampling.LANCZOS
    )

    output = io.BytesIO()

    image.save(
        output,
        format="WEBP",
        quality=88,
        method=6
    )

    filename = uploaded_file.name.rsplit(".", 1)[0] + ".webp"

    return ContentFile(
        output.getvalue(),
        name=filename
    )
