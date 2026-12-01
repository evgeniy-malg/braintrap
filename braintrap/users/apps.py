__all__ = ()

from django.apps import AppConfig


def __dir__():
    return ('UsersConfig',)


class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'users'
    verbose_name = 'Пользователи'
