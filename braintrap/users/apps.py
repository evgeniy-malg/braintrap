__all__ = ('UsersConfig',)

from django.apps import AppConfig
from django.conf import settings
from django.db.models.signals import post_save


def __dir__():
    return __all__


class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'users'
    verbose_name = 'Пользователи'

    def ready(self):
        from users.models import UserInvite

        def create_invite(sender, instance, created, **kwargs):
            if created:
                UserInvite.objects.get_or_create(user=instance)

        post_save.connect(
            create_invite,
            sender=settings.AUTH_USER_MODEL,
            weak=False,
        )
