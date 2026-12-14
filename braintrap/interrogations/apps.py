__all__ = ('InterrogationsConfig',)

from django.apps import AppConfig


class InterrogationsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'interrogations'
    verbose_name = 'Комната допроса'


def __dir__():
    return __all__
