import django.db.models.deletion
from django.db import migrations, models


def fill_attempts(apps, schema_editor):
    StepAnswer = apps.get_model('interrogations', 'StepAnswer')
    StepAttempt = apps.get_model('interrogations', 'StepAttempt')
    for answer in StepAnswer.objects.all():
        options = list(answer.step.options.order_by('id'))
        wrong = [option for option in options if not option.is_correct]
        right = [option for option in options if option.is_correct]
        if answer.is_solved:
            chosen = wrong[: answer.attempts - 1] + right[:1]
        else:
            chosen = wrong[: answer.attempts]

        for option in chosen:
            StepAttempt.objects.create(answer=answer, option=option)


class Migration(migrations.Migration):

    dependencies = [
        ('interrogations', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='StepAttempt',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                (
                    'answer',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='tries',
                        to='interrogations.stepanswer',
                        verbose_name='ответ на шаг',
                    ),
                ),
                (
                    'option',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='attempts',
                        to='interrogations.stepoption',
                        verbose_name='выбранный вариант',
                    ),
                ),
            ],
            options={
                'verbose_name': 'попытка',
                'verbose_name_plural': 'попытки',
                'ordering': ('id',),
                'constraints': [
                    models.UniqueConstraint(
                        fields=('answer', 'option'),
                        name='unique_answer_option',
                    ),
                ],
            },
        ),
        migrations.RunPython(fill_attempts, migrations.RunPython.noop),
        migrations.RemoveField(model_name='stepanswer', name='attempts'),
        migrations.RemoveField(model_name='stepanswer', name='is_solved'),
    ]
