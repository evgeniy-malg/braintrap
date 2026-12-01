__all__ = ()

from django.apps import AppConfig


def __dir__():
    return ('TrapsConfig',)


class TrapsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'traps'
    verbose_name = 'Ловушки'
