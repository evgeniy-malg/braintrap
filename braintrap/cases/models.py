from django.conf import settings
from django.db import models

from traps.models import Trap

__all__ = ('Case', 'Category', 'Option', 'Verdict')


def __dir__():
    return __all__


class Category(models.Model):
    icon = models.CharField(
        'иконка',
        max_length=50,
        blank=True,
        default='',
        help_text='Название иконки с lucide.dev',
    )
    name = models.CharField('название', max_length=100, unique=True)
    description = models.CharField('темы', max_length=200, blank=True)

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'категории'
        ordering = ('id',)

    def __str__(self):
        return self.name


class Case(models.Model):
    title = models.CharField('название', max_length=150)
    statement = models.TextField('заявление')
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        null=True,
        related_name='cases',
        verbose_name='категория',
    )
    is_published = models.BooleanField('опубликовано', default=True)

    class Meta:
        verbose_name = 'дело'
        verbose_name_plural = 'дела'

    def __str__(self):
        return self.title


class Option(models.Model):
    class Letter(models.TextChoices):
        A = 'A'
        B = 'B'
        C = 'C'
        D = 'D'

    case = models.ForeignKey(
        Case,
        on_delete=models.CASCADE,
        related_name='options',
        verbose_name='дело',
    )
    letter = models.CharField('буква', max_length=1, choices=Letter.choices)
    text = models.TextField('текст')
    is_correct = models.BooleanField('верный', default=False)
    trap = models.ForeignKey(
        Trap,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='options',
        verbose_name='ловушка',
    )
    explanation = models.TextField('разбор')

    class Meta:
        verbose_name = 'вариант'
        verbose_name_plural = 'варианты'
        ordering = ('letter',)
        constraints = [
            models.UniqueConstraint(
                fields=('case', 'letter'),
                name='unique_option_letter',
            ),
        ]

    def __str__(self):
        return f'{self.letter}. {self.text[:30]}'


class Verdict(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='verdicts',
        verbose_name='пользователь',
    )
    case = models.ForeignKey(
        Case,
        on_delete=models.CASCADE,
        related_name='verdicts',
        verbose_name='дело',
    )
    option = models.ForeignKey(
        Option,
        on_delete=models.CASCADE,
        verbose_name='выбранный вариант',
    )

    class Meta:
        verbose_name = 'вердикт'
        verbose_name_plural = 'вердикты'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'case'),
                name='unique_user_case',
            ),
        ]
