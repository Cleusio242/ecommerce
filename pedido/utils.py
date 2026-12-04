import os
from django.conf import settings


def link_callback(uri, rel):
    """Converte URLs de /media/ e /static/ em caminhos absolutos no disco."""
    if uri.startswith(settings.MEDIA_URL):
        path = os.path.join(settings.MEDIA_ROOT, uri.replace(settings.MEDIA_URL, "", 1))
    elif uri.startswith(settings.STATIC_URL):
        path = os.path.join(settings.STATIC_ROOT, uri.replace(settings.STATIC_URL, "", 1))
    else:
        return uri  # URL externa ou já absoluta

    if not os.path.isfile(path):
        raise Exception(f"Arquivo não encontrado: {path}")
    return path