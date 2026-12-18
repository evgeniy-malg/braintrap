from django.db import migrations, models


def fill_results(apps, schema_editor):
    IllusionAnswer = apps.get_model('illusions', 'IllusionAnswer')
    answers = IllusionAnswer.objects.select_related('option', 'illusion')
    for answer in answers:
        answer.is_correct = answer.option.is_correct
        answer.xp = answer.illusion.xp if answer.is_correct else 0
        answer.save(update_fields=('is_correct', 'xp'))


class Migration(migrations.Migration):

    dependencies = [
        ('illusions', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='illusionanswer',
            name='is_correct',
            field=models.BooleanField(
                default=False,
                verbose_name='верный ответ',
            ),
        ),
        migrations.AddField(
            model_name='illusionanswer',
            name='xp',
            field=models.PositiveSmallIntegerField(
                default=0,
                verbose_name='получено опыта',
            ),
        ),
        migrations.RunPython(fill_results, migrations.RunPython.noop),
    ]
