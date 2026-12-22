
import io
from pathlib import Path

from PIL import Image, ImageOps

from django.core.files.base import ContentFile
from cloudinary import CloudinaryResource
from cloudinary_storage.storage import MediaCloudinaryStorage


class OptimizedMediaCloudinaryStorage(MediaCloudinaryStorage):

    def _save(self, name, content):

        extension = Path(name).suffix.lower()

        if extension in {
            ".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"
        }:

            try:
                content.seek(0)

                with Image.open(content) as original:

                    image = ImageOps.exif_transpose(original)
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

                    webp_name = str(
                        Path(name).with_suffix(".webp")
                    )

                    content = ContentFile(
                        output.getvalue(),
                        name=webp_name
                    )

                    name = webp_name

            except Exception as error:
                raise ValueError(
                    f"Image WebP conversion failed: {error}"
                ) from error

        return super()._save(name, content)

    def url(self, name):

        name = self._prepend_prefix(name)

        resource = CloudinaryResource(
            name,
            default_resource_type=self._get_resource_type(name),
        )

        return resource.build_url(
            secure=True,
            resource_type="image",
            format="webp",
            quality="auto",
        )