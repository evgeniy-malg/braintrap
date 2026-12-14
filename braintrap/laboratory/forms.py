from django import forms
from laboratory.models import IllusionAnswer

__all__ = ('AnswerForm',)


def __dir__():
    return __all__


class AnswerForm(forms.ModelForm):
    class Meta:
        model = IllusionAnswer
        fields = ('option',)

    def __init__(self, *args, illusion, **kwargs):
        super().__init__(*args, **kwargs)
        option = self.fields['option']
        option.queryset = illusion.option.all()
        option.error_messages['required'] = 'Выберите один вариант.'
