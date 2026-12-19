__all__ = ('InterrogationsConfig',)

from django.apps import AppConfig


def __dir__():
    return __all__


class InterrogationsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'interrogations'
    verbose_name = 'Комната допроса'
