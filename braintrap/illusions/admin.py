from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet

from illusions.models import Illusion, IllusionAnswer, IllusionOption

__all__ = ()


def __dir__():
    return __all__


class OptionFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        options = [
            form.cleaned_data
            for form in self.forms
            if form.cleaned_data and not form.cleaned_data.get('DELETE')
        ]

        if len(options) != 3:
            raise ValidationError('Нужно ровно 3 варианта.')

        correct = [option for option in options if option['is_correct']]
        if len(correct) != 1:
            raise ValidationError('Верный вариант должен быть ровно один.')


class IllusionOptionInline(admin.TabularInline):
    model = IllusionOption
    formset = OptionFormSet
    extra = 3
    max_num = 3


@admin.register(Illusion)
class IllusionAdmin(admin.ModelAdmin):
    list_display = ('title', 'xp', 'is_published')
    list_editable = ('is_published',)
    inlines = (IllusionOptionInline,)


@admin.register(IllusionAnswer)
class IllusionAnswerAdmin(admin.ModelAdmin):
    list_display = ('user', 'illusion', 'option', 'is_correct', 'xp')
    list_select_related = ('user', 'illusion', 'option')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
