__all__ = ()

from django.apps import AppConfig


def __dir__():
    return ('HomepageConfig',)


class HomepageConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'homepage'
    verbose_name = 'Главная'
