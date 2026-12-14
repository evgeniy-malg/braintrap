from django.conf import settings
from django.db import models
import sorl.thumbnail

__all__ = (
    'Illusion',
    'IllusionOption',
    'IllusionAnswer',
)


def __dir__():
    return __all__


class Illusion(models.Model):
    def image_path(self, filename):
        return f'illusions/{filename}'

    image = models.ImageField(
        verbose_name='иллюзия',
        upload_to=image_path,
        null=True,
        blank=True,
    )
    title = models.CharField(
        'название',
        max_length=100,
        unique=True,
    )
    question = models.CharField(
        'вопрос',
        max_length=150,
    )
    explanation = models.CharField(
        'разбор',
        max_length=150,
    )
    xp = models.IntegerField(
        'опыт',
        default=0,
        null=False,
    )
    is_published = models.BooleanField(
        'опубликовано',
        default=True,
    )

    @property
    def get_image_400x300(self):
        return sorl.thumbnail.get_thumbnail(
            self.image,
            '400x300',
            crop='center',
            quality=51,
        )

    @property
    def get_image_800x600_noop(self):
        return sorl.thumbnail.get_thumbnail(
            self.image,
            '800x600',
            crop='noop',
            quality=51,
        )

    class Meta:
        verbose_name = 'иллюзия'
        verbose_name_plural = 'иллюзии'

    def __str__(self):
        return self.title


class IllusionOption(models.Model):
    class Letter(models.TextChoices):
        A = 'A'
        B = 'B'
        C = 'C'

    illusion = models.ForeignKey(
        Illusion,
        on_delete=models.CASCADE,
        related_name='option',
        verbose_name='иллюзия',
    )
    text = models.TextField(
        'текст',
    )
    letter = models.CharField(
        'буква',
        max_length=1,
        choices=Letter.choices,
    )
    is_correct = models.BooleanField(
        'верный',
        default=False,
    )

    class Meta:
        verbose_name = 'вариант'
        verbose_name_plural = 'варианты'


class IllusionAnswer(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='answer',
        verbose_name='пользователь',
    )
    illusion = models.ForeignKey(
        Illusion,
        on_delete=models.CASCADE,
        related_name='answer',
        verbose_name='иллюзия',
    )
    option = models.ForeignKey(
        IllusionOption,
        on_delete=models.CASCADE,
        verbose_name='выбранный ответ',
    )

    class Meta:
        verbose_name = 'ответ'
        verbose_name_plural = 'ответ'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'illusion'),
                name='unique_user_illusion',
            ),
        ]
