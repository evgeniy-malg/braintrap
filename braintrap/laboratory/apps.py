__all__ = ('LaboratoryConfig',)


from django.apps import AppConfig


def __dir__():
    return __all__


class LaboratoryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'laboratory'
