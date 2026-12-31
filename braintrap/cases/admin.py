from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db.models import Prefetch
from django.forms import BaseInlineFormSet

from cases.models import Case, Category, Confidence, Option, Verdict

__all__ = ()


def __dir__():
    return __all__


LOCKED_MESSAGE = (
    'На это дело уже отвечали игроки, поэтому нельзя менять верный вариант, '
    'ловушки и удалять варианты: изменятся их баллы. Опечатки в тексте '
    'исправлять можно. Чтобы поменять смысл, снимите дело с публикации '
    'и создайте новое.'
)


class OptionFormSet(BaseInlineFormSet):
    def check_locked(self):
        if not self.instance.pk or not self.instance.verdicts.exists():
            return

        for form in self.forms:
            if not form.instance.pk:
                if form.has_changed():
                    raise ValidationError(LOCKED_MESSAGE)

                continue

            changed = set(form.changed_data)
            if form.cleaned_data.get('DELETE') or changed & {
                Option.is_correct.field.name,
                Option.trap.field.name,
                Option.letter.field.name,
            }:
                raise ValidationError(LOCKED_MESSAGE)

    def clean(self):
        super().clean()
        self.check_locked()
        options = [
            form.cleaned_data
            for form in self.forms
            if form.cleaned_data and not form.cleaned_data.get('DELETE')
        ]

        if len(options) != 4:
            raise ValidationError('Нужно ровно 4 варианта.')

        is_correct = Option.is_correct.field.name
        trap = Option.trap.field.name
        correct = [option for option in options if option[is_correct]]
        if len(correct) != 1:
            raise ValidationError('Верный вариант должен быть ровно один.')

        for option in options:
            if option[is_correct] and option[trap]:
                raise ValidationError(
                    'У верного варианта не должно быть ловушки.',
                )

            if not option[is_correct] and not option[trap]:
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
    list_display = (
        Category.name.field.name,
        Category.icon.field.name,
        Category.description.field.name,
    )


@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = (
        Case.title.field.name,
        Case.category.field.name,
        Case.is_published.field.name,
    )
    list_select_related = (Case.category.field.name,)
    list_editable = (Case.is_published.field.name,)
    list_filter = (Case.category.field.name,)
    inlines = (OptionInline,)


class ConfidenceFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return

        rows = [
            form.cleaned_data
            for form in self.forms
            if form.cleaned_data and not form.cleaned_data.get('DELETE')
        ]

        if not self.instance.case_id:
            return

        expected_ids = set(
            self.instance.case.options.values_list(
                Option.id.field.name,
                flat=True,
            ),
        )
        option = Confidence.option.field.name
        value = Confidence.value.field.name
        actual_ids = {row[option].id for row in rows if row.get(option)}

        if len(rows) != 4 or actual_ids != expected_ids:
            raise ValidationError(
                'Нужны проценты для всех 4 вариантов выбранного дела.',
            )

        values = [row[value] for row in rows]
        if sum(values) != 100:
            raise ValidationError('Сумма уверенности должна быть ровно 100%.')

        max_value = max(values)
        if values.count(max_value) > 1:
            raise ValidationError(
                'У одного варианта должно быть больше процентов, '
                'чем у каждого из остальных.',
            )

        leader = max(rows, key=lambda row: row[value])[option]
        if self.instance.option_id and leader.id != self.instance.option_id:
            raise ValidationError(
                'Выбранный вариант вердикта должен совпадать '
                'с вариантом, у которого максимальный процент.',
            )


class ConfidenceInline(admin.TabularInline):
    model = Confidence
    extra = 0

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Verdict)
class VerdictAdmin(admin.ModelAdmin):
    list_display = (
        Verdict.user.field.name,
        Verdict.case.field.name,
        Verdict.option.field.name,
        'score',
    )
    list_select_related = (
        Verdict.user.field.name,
        Verdict.case.field.name,
        Verdict.option.field.name,
    )
    inlines = (ConfidenceInline,)

    def get_queryset(self, request):
        confidences = Confidence.objects.select_related(
            Confidence.option.field.name,
        )
        return (
            super()
            .get_queryset(request)
            .prefetch_related(
                Prefetch(Verdict.confidences.rel.name, queryset=confidences),
            )
        )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
