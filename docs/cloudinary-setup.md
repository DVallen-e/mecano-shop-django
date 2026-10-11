# Cloudinary product image storage

Product images use Cloudinary when all three Cloudinary credentials are set.
Without them, Django keeps using local storage for development.

## Render

In the Render service's **Environment** settings, add:

- `CLOUDINARY_CLOUD_NAME`
- `CLOUDINARY_API_KEY`
- `CLOUDINARY_API_SECRET`

Get these values from the Cloudinary Console dashboard. Keep the API secret in
Render's environment settings; do not commit it to the repository. Redeploy
after setting the values. Product images uploaded through Django Admin will
then be stored in Cloudinary and served from Cloudinary URLs.

Image URLs request `f_auto,q_auto`: Cloudinary returns a browser-compatible
modern format such as WebP or AVIF and chooses a suitable compression level.
This optimizes delivery without changing the uploaded originals.

## Local development

Copy the same three values into the local `.env` file to test Cloudinary, or
leave them unset to store uploads under `media/` as before.

Files already in local `media/` are not copied to Cloudinary automatically.
Upload those product images again through Django Admin after deployment.
