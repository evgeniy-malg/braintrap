from django.conf import settings
from django.db import models
import sorl.thumbnail

__all__ = ('Illusion', 'IllusionAnswer', 'IllusionOption')


def __dir__():
    return __all__


class Illusion(models.Model):
    title = models.CharField('название', max_length=100, unique=True)
    image = models.ImageField('картинка', upload_to='illusions/')
    question = models.CharField('вопрос', max_length=150)
    explanation = models.TextField('разбор')
    xp = models.PositiveSmallIntegerField(
        'опыт за верный ответ',
        default=10,
    )
    is_published = models.BooleanField('опубликовано', default=True)

    class Meta:
        ordering = ('id',)
        verbose_name = 'иллюзия'
        verbose_name_plural = 'иллюзии'

    def __str__(self):
        return self.title

    @property
    def small_image(self):
        return sorl.thumbnail.get_thumbnail(
            self.image,
            '400x300',
            crop='center',
            quality=80,
        )

    @property
    def big_image(self):
        return sorl.thumbnail.get_thumbnail(
            self.image,
            '900x700',
            crop='noop',
            quality=85,
        )


class IllusionOption(models.Model):
    class Letter(models.TextChoices):
        A = 'A'
        B = 'B'
        C = 'C'

    illusion = models.ForeignKey(
        Illusion,
        on_delete=models.CASCADE,
        related_name='options',
        verbose_name='иллюзия',
    )
    letter = models.CharField('буква', max_length=1, choices=Letter.choices)
    text = models.CharField('текст', max_length=150)
    is_correct = models.BooleanField('верный', default=False)

    class Meta:
        ordering = ('letter',)
        verbose_name = 'вариант'
        verbose_name_plural = 'варианты'
        constraints = [
            models.UniqueConstraint(
                fields=('illusion', 'letter'),
                name='unique_illusion_letter',
            ),
        ]

    def __str__(self):
        return f'{self.letter}. {self.text}'


class IllusionAnswer(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='illusion_answers',
        verbose_name='пользователь',
    )
    illusion = models.ForeignKey(
        Illusion,
        on_delete=models.CASCADE,
        related_name='answers',
        verbose_name='иллюзия',
    )
    option = models.ForeignKey(
        IllusionOption,
        on_delete=models.CASCADE,
        verbose_name='выбранный вариант',
    )
    is_correct = models.BooleanField('верный ответ', default=False)
    xp = models.PositiveSmallIntegerField('получено опыта', default=0)

    class Meta:
        verbose_name = 'ответ'
        verbose_name_plural = 'ответы'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'illusion'),
                name='unique_user_illusion',
            ),
        ]

    def __str__(self):
        return f'{self.user} — {self.illusion}'
