from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction

from cases.models import Confidence, Verdict

__all__ = ('ConfidenceForm',)


def __dir__():
    return __all__


class ConfidenceForm(forms.Form):
    def __init__(self, *args, case, **kwargs):
        super().__init__(*args, **kwargs)
        self.options = list(case.options.all())
        for option in self.options:
            self.fields[self.field_name(option)] = forms.IntegerField(
                min_value=0,
                max_value=100,
                initial=100 // len(self.options),
                widget=forms.NumberInput(
                    attrs={'type': 'range', 'class': 'confidence-slider'},
                ),
            )

    @staticmethod
    def field_name(option):
        return f'option_{option.id}'

    @property
    def rows(self):
        return [
            (option, self[self.field_name(option)]) for option in self.options
        ]

    def clean(self):
        cleaned_data = super().clean()
        values = [
            cleaned_data.get(self.field_name(option))
            for option in self.options
        ]
        if None in values:
            return cleaned_data

        if sum(values) != 100:
            raise ValidationError('Сумма уверенности должна быть ровно 100%.')

        if values.count(max(values)) > 1:
            raise ValidationError(
                'У одного варианта должно быть больше процентов, '
                'чем у каждого из остальных. Например, 40/30/20/10.',
            )

        return cleaned_data

    def save(self, user, case):
        values = {
            option: self.cleaned_data[self.field_name(option)]
            for option in self.options
        }
        best = max(values, key=values.get)
        with transaction.atomic():
            verdict = Verdict.objects.create(
                user=user,
                case=case,
                option=best,
            )
            Confidence.objects.bulk_create(
                [
                    Confidence(verdict=verdict, option=option, value=value)
                    for option, value in values.items()
                ],
            )

        return verdict
