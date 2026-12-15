from django.apps import AppConfig

__all__ = ('IllusionsConfig',)


def __dir__():
    return __all__


class IllusionsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'illusions'
    verbose_name = 'иллюзии'
