from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet

from interrogations.models import (
    Evidence,
    Interrogation,
    Step,
    StepAnswer,
    StepAttempt,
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
    fields = (Step.number.field.name, Step.question.field.name)
    extra = 0
    show_change_link = True


@admin.register(Interrogation)
class InterrogationAdmin(admin.ModelAdmin):
    list_display = (
        Interrogation.title.field.name,
        Interrogation.difficulty.field.name,
        Interrogation.is_published.field.name,
    )
    list_editable = (Interrogation.is_published.field.name,)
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

        is_correct = StepOption.is_correct.field.name
        correct = [option for option in options if option[is_correct]]
        if len(correct) != 1:
            raise ValidationError('Верный вариант должен быть ровно один.')


class StepOptionInline(admin.TabularInline):
    model = StepOption
    formset = StepOptionFormSet
    extra = 4


@admin.register(Step)
class StepAdmin(admin.ModelAdmin):
    list_display = (
        Step.interrogation.field.name,
        Step.number.field.name,
        Step.question.field.name,
    )
    list_filter = (Step.interrogation.field.name,)
    inlines = (StepOptionInline,)


class StepAttemptInline(admin.TabularInline):
    model = StepAttempt
    extra = 0
    can_delete = False
    readonly_fields = (StepAttempt.option.field.name,)

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(StepAnswer)
class StepAnswerAdmin(admin.ModelAdmin):
    list_display = (
        StepAnswer.user.field.name,
        StepAnswer.step.field.name,
        'attempts',
        'is_solved',
        'points',
    )
    inlines = (StepAttemptInline,)

    def get_queryset(self, request):
        step = StepAnswer.step.field.name
        tries = StepAnswer.tries.rel.name
        return (
            super()
            .get_queryset(request)
            .select_related(
                StepAnswer.user.field.name,
                f'{step}__{Step.interrogation.field.name}',
            )
            .prefetch_related(f'{tries}__{StepAttempt.option.field.name}')
        )
