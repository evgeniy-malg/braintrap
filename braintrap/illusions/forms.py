from django import forms

from illusions.models import IllusionAnswer

__all__ = ('AnswerForm',)


def __dir__():
    return __all__


class AnswerForm(forms.ModelForm):
    class Meta:
        model = IllusionAnswer
        fields = (IllusionAnswer.option.field.name,)
        error_messages = {
            IllusionAnswer.option.field.name: {
                'required': 'Выбери один вариант.',
            },
        }

    def __init__(self, *args, illusion, **kwargs):
        super().__init__(*args, **kwargs)
        option = IllusionAnswer.option.field.name
        self.fields[option].queryset = illusion.options.all()
