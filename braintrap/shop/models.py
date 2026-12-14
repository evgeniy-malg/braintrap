from django.conf import settings
from django.db import models

__all__ = ('Purchase', 'ShopItem')


def __dir__():
    return __all__


class ShopItem(models.Model):
    class Kind(models.TextChoices):
        FRAME = 'frame', 'рамка'
        WINGS = 'wings', 'крылья'
        GLOW = 'glow', 'свечение'
        TITLE = 'title', 'титул'

    kind = models.CharField('вид', max_length=10, choices=Kind.choices)
    name = models.CharField('название', max_length=100)
    description = models.CharField('описание', max_length=200, blank=True)
    price = models.PositiveIntegerField('цена, XP')
    css_class = models.CharField(
        'CSS-класс',
        max_length=50,
        blank=True,
        help_text='Для титула оставь пустым — покажется название',
    )

    class Meta:
        verbose_name = 'товар'
        verbose_name_plural = 'товары'
        ordering = ('kind', 'price')

    def __str__(self):
        return self.name


class Purchase(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='purchases',
        verbose_name='пользователь',
    )
    item = models.ForeignKey(
        ShopItem,
        on_delete=models.CASCADE,
        related_name='purchases',
        verbose_name='товар',
    )
    price = models.PositiveIntegerField('цена покупки, XP', default=0)
    is_equipped = models.BooleanField('надето', default=False)

    class Meta:
        verbose_name = 'покупка'
        verbose_name_plural = 'покупки'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'item'),
                name='unique_user_item',
            ),
        ]

    def __str__(self):
        return f'{self.user} — {self.item}'
