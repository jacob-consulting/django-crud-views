from importlib import metadata

from django.conf import settings


def project_info(request):  # NOSONAR S1172: Django context-processor signature
    return {
        "demo_mode": getattr(settings, "DEMO_MODE", False),
        "crud_views_version": metadata.version("django-crud-views"),
    }
