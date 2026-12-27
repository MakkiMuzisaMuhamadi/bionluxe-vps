"""Small copies of uploaded pictures, so pages do not send the full originals.

Copies are made the first time they are needed and kept in media/thumbs/.
The originals are never changed. `manage.py make_thumbnails` makes them all
ahead of time.
"""
import logging
import os
import tempfile

from django.conf import settings
from PIL import Image, ImageOps

logger = logging.getLogger(__name__)

FORMATS = {"webp": "WEBP", "jpg": "JPEG"}


def thumbnail_url(image, size, ext="webp"):
    """URL of a copy of `image` that fits in size x size.

    Falls back to the original if a copy cannot be made.
    """
    if not image:
        return ""

    try:
        relative = f"thumbs/{size}/{image.name}.{ext}"
        target = os.path.join(settings.MEDIA_ROOT, relative)

        if (
            not os.path.exists(target)
            or os.path.getmtime(target) < os.path.getmtime(image.path)
        ):
            _make_copy(image.path, target, size, FORMATS[ext])

        return image.storage.url(relative)
    except Exception:
        logger.warning("Could not make a small copy of %s", image.name, exc_info=True)
        return image.url


def _make_copy(source, target, size, image_format):
    os.makedirs(os.path.dirname(target), exist_ok=True)

    with Image.open(source) as original:
        picture = ImageOps.exif_transpose(original)
        picture.thumbnail((size, size))

        has_alpha = "A" in picture.getbands() or "transparency" in picture.info
        if has_alpha:
            picture = picture.convert("RGBA")
            if image_format == "JPEG":
                white = Image.new("RGBA", picture.size, "white")
                picture = Image.alpha_composite(white, picture).convert("RGB")
        else:
            picture = picture.convert("RGB")

        # Written to a temporary file first, so a visitor never gets half a picture.
        handle, temporary = tempfile.mkstemp(dir=os.path.dirname(target))
        try:
            with os.fdopen(handle, "wb") as output:
                picture.save(output, image_format, quality=80)
            os.chmod(temporary, 0o644)
            os.replace(temporary, target)
        except BaseException:
            os.unlink(temporary)
            raise
