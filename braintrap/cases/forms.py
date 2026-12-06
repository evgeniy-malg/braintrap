from django import forms

from cases.models import Verdict

__all__ = ('VerdictForm',)


def __dir__():
    return __all__


class VerdictForm(forms.ModelForm):
    class Meta:
        model = Verdict
        fields = ('option',)

    def __init__(self, *args, case, **kwargs):
        super().__init__(*args, **kwargs)
        option = self.fields['option']
        option.queryset = case.options.all()
        option.error_messages['required'] = 'Выберите один вариант.'
