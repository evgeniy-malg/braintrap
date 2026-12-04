from django.conf import settings
from django.db import models

from traps.models import Trap

__all__ = ('Case', 'Option', 'Verdict')


def __dir__():
    return __all__


class Case(models.Model):
    title = models.CharField('название', max_length=150)
    statement = models.TextField('заявление')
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
