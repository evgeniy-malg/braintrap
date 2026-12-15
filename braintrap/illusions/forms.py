from django import forms

from illusions.models import IllusionAnswer

__all__ = ('AnswerForm',)


def __dir__():
    return __all__


class AnswerForm(forms.ModelForm):
    class Meta:
        model = IllusionAnswer
        fields = ('option',)
        error_messages = {
            'option': {'required': 'Выбери один вариант.'},
        }

    def __init__(self, *args, illusion, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['option'].queryset = illusion.options.all()
