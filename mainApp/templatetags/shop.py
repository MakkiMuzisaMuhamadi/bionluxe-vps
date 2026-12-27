from django import template

from mainApp.thumbnails import thumbnail_url

register = template.Library()


@register.filter
def thumb(image, size):
    """{{ product.image|thumb:480 }}"""
    return thumbnail_url(image, size)


@register.filter
def share_image(image):
    """JPEG copy for link previews, which do not all accept WebP."""
    return thumbnail_url(image, 800, "jpg")


@register.filter
def one_line(text):
    return " ".join(str(text).split())


@register.simple_tag(takes_context=True)
def absolute_url(context, path):
    return context["request"].build_absolute_uri(path)
