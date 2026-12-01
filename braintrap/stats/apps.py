__all__ = ()

from django.apps import AppConfig


def __dir__():
    return ('StatsConfig',)


class StatsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'stats'
    verbose_name = 'Статистика'
