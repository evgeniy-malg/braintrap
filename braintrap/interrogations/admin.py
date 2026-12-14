from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet

from interrogations.models import (
    Evidence,
    Interrogation,
    Step,
    StepAnswer,
    StepOption,
    Suspect,
)

__all__ = ()


def __dir__():
    return __all__


class SuspectInline(admin.StackedInline):
    model = Suspect
    extra = 3


class EvidenceInline(admin.TabularInline):
    model = Evidence
    extra = 4


class StepInline(admin.TabularInline):
    model = Step
    fields = ('number', 'question')
    extra = 0
    show_change_link = True


@admin.register(Interrogation)
class InterrogationAdmin(admin.ModelAdmin):
    list_display = ('title', 'difficulty', 'is_published')
    list_editable = ('is_published',)
    inlines = (SuspectInline, EvidenceInline, StepInline)


class StepOptionFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        options = [
            form.cleaned_data
            for form in self.forms
            if form.cleaned_data and not form.cleaned_data.get('DELETE')
        ]

        if len(options) < 2:
            raise ValidationError('Нужно хотя бы 2 варианта.')

        correct = [option for option in options if option['is_correct']]
        if len(correct) != 1:
            raise ValidationError('Верный вариант должен быть ровно один.')


class StepOptionInline(admin.TabularInline):
    model = StepOption
    formset = StepOptionFormSet
    extra = 4


@admin.register(Step)
class StepAdmin(admin.ModelAdmin):
    list_display = ('interrogation', 'number', 'question')
    list_filter = ('interrogation',)
    inlines = (StepOptionInline,)


@admin.register(StepAnswer)
class StepAnswerAdmin(admin.ModelAdmin):
    list_display = ('user', 'step', 'attempts', 'is_solved', 'points')
