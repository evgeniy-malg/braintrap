from django.db import models

__all__ = ('Trap',)


def __dir__():
    return __all__


class Trap(models.Model):
    name = models.CharField('название', max_length=100, unique=True)
    description = models.TextField('описание')
    icon = models.CharField(
        'иконка',
        max_length=50,
        blank=True,
        default='',
        help_text='Название иконки с lucide.dev',
    )

    class Meta:
        verbose_name = 'ловушка'
        verbose_name_plural = 'ловушки'
        ordering = ('name',)

    def __str__(self):
        return self.name
