__all__ = ()

from django.apps import AppConfig


def __dir__():
    return ('CasesConfig',)


class CasesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cases'
    verbose_name = 'Расследования'
