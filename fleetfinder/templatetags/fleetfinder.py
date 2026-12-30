"""
Versioned static URLs to break browser caches when changing the app version
"""

# Third Party
from sri.templatetags import sri

# Django
from django.conf import settings
from django.forms.utils import flatatt
from django.template.defaulttags import register

# Alliance Auth
from allianceauth.services.hooks import get_extension_logger

# AA Fleet Finder
from fleetfinder.providers.applogger import AppLogger

logger = AppLogger(my_logger=get_extension_logger(name=__name__))


@register.filter
def get_item(dictionary: dict | None, key: str) -> str | None:
    """
    Little helper: get a key from a dictionary

    :param dictionary:
    :param key:
    :return:
    """

    if dictionary is None:
        return None

    return dictionary.get(key, None)


@register.simple_tag
def fleetfinder_sri(path: str) -> str:
    """
    Template tag :: get SRI attributes for a static file
    example: <script src="{% static 'js/app.js' %}" {% fleetfinder_sri 'js/app.js' %}></script>

    :param path:
    :return:
    """

    if hasattr(sri, "sri_attrs"):
        return sri.sri_attrs(path)

    # AA 5 uses django-sri < 1, which provides the hash separately.
    if not getattr(settings, "USE_SRI", not settings.DEBUG):
        return ""

    return flatatt(
        {"integrity": sri.sri_integrity_static(path), "crossorigin": "anonymous"}
    )
