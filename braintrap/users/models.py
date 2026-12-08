__all__ = ('Friendship', 'UserInvite')

import secrets

from django.conf import settings
from django.db import models


def generate_invite_code():
    return secrets.token_urlsafe(8)


class UserInvite(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='invite',
        verbose_name='пользователь',
    )
    code = models.CharField(
        'код приглашения',
        max_length=32,
        unique=True,
        default=generate_invite_code,
    )

    class Meta:
        verbose_name = 'инвайт-код'
        verbose_name_plural = 'инвайт-коды'

    def __str__(self):
        return f'{self.user}: {self.code}'


class Friendship(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='friendships',
        verbose_name='пользователь',
    )
    friend = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='friend_of',
        verbose_name='друг',
    )
    created_at = models.DateTimeField('дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'дружба'
        verbose_name_plural = 'друзья'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'friend'),
                name='unique_friendship',
            ),
            models.CheckConstraint(
                condition=~models.Q(user=models.F('friend')),
                name='prevent_self_friendship',
            ),
        ]

    def __str__(self):
        return f'{self.user} -> {self.friend}'


def __dir__():
    return __all__
