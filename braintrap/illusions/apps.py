__all__ = ('IllusionsConfig',)


from django.apps import AppConfig


def __dir__():
    return __all__


class IllusionsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'illusions'
