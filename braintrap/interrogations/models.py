from django.conf import settings
from django.db import models

__all__ = (
    'Evidence',
    'Interrogation',
    'Step',
    'StepAnswer',
    'StepAttempt',
    'StepOption',
    'Suspect',
)


def __dir__():
    return __all__


class Interrogation(models.Model):
    class Difficulty(models.TextChoices):
        EASY = 'easy', 'лёгкая'
        MEDIUM = 'medium', 'средняя'
        HARD = 'hard', 'высокая'

    title = models.CharField('название', max_length=150)
    story = models.TextField('сюжет')
    difficulty = models.CharField(
        'сложность',
        max_length=10,
        choices=Difficulty.choices,
        default=Difficulty.MEDIUM,
    )
    conclusion = models.TextField('итоговый вывод')
    is_published = models.BooleanField('опубликовано', default=True)

    class Meta:
        verbose_name = 'допрос'
        verbose_name_plural = 'допросы'
        ordering = ('id',)

    def __str__(self):
        return self.title


class Suspect(models.Model):
    interrogation = models.ForeignKey(
        Interrogation,
        on_delete=models.CASCADE,
        related_name='suspects',
        verbose_name='допрос',
    )
    name = models.CharField('имя', max_length=100)
    role = models.CharField('кто он', max_length=150)
    testimony = models.TextField(
        'показания',
        help_text='Каждая реплика с новой строки',
    )

    class Meta:
        verbose_name = 'подозреваемый'
        verbose_name_plural = 'подозреваемые'
        ordering = ('id',)

    def __str__(self):
        return self.name


class Evidence(models.Model):
    interrogation = models.ForeignKey(
        Interrogation,
        on_delete=models.CASCADE,
        related_name='evidence',
        verbose_name='допрос',
    )
    text = models.CharField('улика', max_length=300)

    class Meta:
        verbose_name = 'улика'
        verbose_name_plural = 'улики'
        ordering = ('id',)

    def __str__(self):
        return self.text[:50]


class Step(models.Model):
    interrogation = models.ForeignKey(
        Interrogation,
        on_delete=models.CASCADE,
        related_name='steps',
        verbose_name='допрос',
    )
    number = models.PositiveSmallIntegerField('номер шага')
    question = models.CharField('вопрос', max_length=300)
    hint = models.TextField('подсказка после первой ошибки')
    explanation = models.TextField('разбор')

    class Meta:
        verbose_name = 'шаг'
        verbose_name_plural = 'шаги'
        ordering = ('interrogation', 'number')
        constraints = [
            models.UniqueConstraint(
                fields=('interrogation', 'number'),
                name='unique_step_number',
            ),
        ]

    def __str__(self):
        return f'{self.interrogation}: шаг {self.number}'


class StepOption(models.Model):
    step = models.ForeignKey(
        Step,
        on_delete=models.CASCADE,
        related_name='options',
        verbose_name='шаг',
    )
    text = models.CharField('текст', max_length=300)
    is_correct = models.BooleanField('верный', default=False)

    class Meta:
        verbose_name = 'вариант'
        verbose_name_plural = 'варианты'
        ordering = ('id',)

    def __str__(self):
        return self.text[:50]


class StepAnswer(models.Model):
    FULL_POINTS = 10

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='step_answers',
        verbose_name='пользователь',
    )
    step = models.ForeignKey(
        Step,
        on_delete=models.CASCADE,
        related_name='answers',
        verbose_name='шаг',
    )

    class Meta:
        verbose_name = 'ответ на шаг'
        verbose_name_plural = 'ответы на шаги'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'step'),
                name='unique_user_step',
            ),
        ]

    def __str__(self):
        return f'{self.user} — {self.step}'

    @property
    def attempts(self):
        return len(self.tries.all())

    @property
    def is_solved(self):
        return any(attempt.option.is_correct for attempt in self.tries.all())

    @property
    def wrong_option_ids(self):
        return {
            attempt.option_id
            for attempt in self.tries.all()
            if not attempt.option.is_correct
        }

    @property
    def is_finished(self):
        return self.is_solved or self.attempts >= 2

    @property
    def points(self):
        if not self.is_solved:
            return 0

        if self.attempts == 1:
            return self.FULL_POINTS

        return self.FULL_POINTS // 2


class StepAttempt(models.Model):
    answer = models.ForeignKey(
        StepAnswer,
        on_delete=models.CASCADE,
        related_name='tries',
        verbose_name='ответ на шаг',
    )
    option = models.ForeignKey(
        StepOption,
        on_delete=models.CASCADE,
        related_name='attempts',
        verbose_name='выбранный вариант',
    )

    class Meta:
        verbose_name = 'попытка'
        verbose_name_plural = 'попытки'
        ordering = ('id',)
        constraints = [
            models.UniqueConstraint(
                fields=('answer', 'option'),
                name='unique_answer_option',
            ),
        ]

    def __str__(self):
        return f'{self.answer} → {self.option}'
