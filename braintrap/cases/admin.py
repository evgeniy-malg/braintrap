from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet

from cases.models import Case, Category, Confidence, Option, Verdict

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

        if len(options) != 4:
            raise ValidationError('Нужно ровно 4 варианта.')

        correct = [option for option in options if option['is_correct']]
        if len(correct) != 1:
            raise ValidationError('Верный вариант должен быть ровно один.')

        for option in options:
            if option['is_correct'] and option['trap']:
                raise ValidationError(
                    'У верного варианта не должно быть ловушки.',
                )

            if not option['is_correct'] and not option['trap']:
                raise ValidationError(
                    'У неверного варианта нужна ловушка.',
                )


class OptionInline(admin.TabularInline):
    model = Option
    formset = OptionFormSet
    extra = 4
    max_num = 4


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'description')


@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_published')
    list_editable = ('is_published',)
    list_filter = ('category',)
    inlines = (OptionInline,)


class ConfidenceInline(admin.TabularInline):
    model = Confidence
    extra = 0


@admin.register(Verdict)
class VerdictAdmin(admin.ModelAdmin):
    list_display = ('user', 'case', 'option', 'score')
    inlines = (ConfidenceInline,)
