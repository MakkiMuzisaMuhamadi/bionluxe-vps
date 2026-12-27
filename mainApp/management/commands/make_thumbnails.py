from django.core.management.base import BaseCommand

from mainApp.models import Brands, Categories, ProductImage, Products, SlideImage
from mainApp.thumbnails import thumbnail_url

# The sizes used in the templates
SIZES = [
    (Products, [(160, "webp"), (480, "webp"), (1000, "webp"), (800, "jpg")]),
    (ProductImage, [(160, "webp"), (1000, "webp")]),
    (Brands, [(320, "webp")]),
    (Categories, [(320, "webp")]),
    (SlideImage, [(1600, "webp")]),
]


class Command(BaseCommand):
    help = "Make the small copies of all uploaded pictures."

    def handle(self, *args, **options):
        failed = 0
        for model, sizes in SIZES:
            for item in model.objects.all():
                for size, ext in sizes:
                    if "/thumbs/" not in thumbnail_url(item.image, size, ext):
                        failed += 1
                        self.stderr.write(f"Failed: {item.image.name} at {size}")
        self.stdout.write(f"Done, {failed} failed.")
