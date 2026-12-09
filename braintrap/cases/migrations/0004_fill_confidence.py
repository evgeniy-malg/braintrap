from django.db import migrations


def fill_confidence(apps, schema_editor):
    Verdict = apps.get_model('cases', 'Verdict')
    Confidence = apps.get_model('cases', 'Confidence')

    for verdict in Verdict.objects.all():
        for option in verdict.case.options.all():
            value = 100 if option.id == verdict.option_id else 0
            Confidence.objects.create(
                verdict=verdict,
                option=option,
                value=value,
            )


class Migration(migrations.Migration):

    dependencies = [
        ('cases', '0003_confidence'),
    ]

    operations = [
        migrations.RunPython(fill_confidence, migrations.RunPython.noop),
    ]
