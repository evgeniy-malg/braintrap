from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

__all__ = ('StatGuess', 'StatQuestion')


def __dir__():
    return __all__


class StatQuestion(models.Model):
    title = models.CharField(
        'короткое название',
        max_length=80,
        blank=True,
        help_text='Коротко для списка справа,'
        ' например: Водители лучше среднего',
    )
    prompt = models.CharField(
        'вопрос',
        max_length=255,
        help_text='Например: Какой процент людей верит в гороскопы?',
    )
    hint = models.TextField(
        'контекст или пояснение',
        blank=True,
        help_text='Краткое описание исследования или ситуации',
    )
    actual_percent = models.PositiveSmallIntegerField(
        'фактический процент (%)',
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    source = models.CharField(
        'источник данных',
        max_length=255,
        blank=True,
        help_text='Например: Опрос ВЦИОМ / исследование психологов',
    )
    is_published = models.BooleanField('опубликовано', default=True)
    order = models.PositiveIntegerField('порядок', default=0)

    class Meta:
        verbose_name = 'вопрос на интуицию (из жизни)'
        verbose_name_plural = 'вопросы на интуицию (из жизни)'
        ordering = ('order', 'id')

    def __str__(self):
        return f'{self.title or self.prompt} ({self.actual_percent}%)'


class StatGuess(models.Model):
    class Kind(models.TextChoices):
        LIFE = 'life', 'Из жизни'
        CASE_SOLVED = 'case_solved', 'Процент раскрытия дела'
        TRAP_CAUGHT = 'trap_caught', 'Процент попадания в ловушку'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='stat_guesses',
        verbose_name='пользователь',
    )
    kind = models.CharField(
        'тип вопроса',
        max_length=20,
        choices=Kind.choices,
    )
    target_id = models.PositiveIntegerField('ID объекта')
    guess = models.PositiveSmallIntegerField(
        'прогноз (%)',
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    actual = models.PositiveSmallIntegerField(
        'фактический процент на момент ответа',
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    created_at = models.DateTimeField('дата ответа', auto_now_add=True)

    class Meta:
        verbose_name = 'прогноз статистики'
        verbose_name_plural = 'прогнозы статистики'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'kind', 'target_id'),
                name='unique_user_stat_guess',
            ),
        ]

    @property
    def error(self):
        return abs(self.guess - self.actual)

    def __str__(self):
        return f'{self.user}: {self.kind} #{self.target_id} -> {self.guess}%'
