from cloudinary import CloudinaryResource
from cloudinary_storage.storage import MediaCloudinaryStorage


class OptimizedMediaCloudinaryStorage(MediaCloudinaryStorage):
    def url(self, name):
        name = self._prepend_prefix(name)
        resource = CloudinaryResource(
            name,
            default_resource_type=self._get_resource_type(name),
        )
        return resource.build_url(
            fetch_format="auto",
            quality="auto",
            secure=True,
        )
