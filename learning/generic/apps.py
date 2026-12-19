from django.apps import AppConfig


class GenericConfig(AppConfig):
    name = 'generic'

    def ready(self):
        from . import signals  # noqa: F401
