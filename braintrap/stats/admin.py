from django.contrib import admin
from django.contrib.auth import get_user_model

from stats.models import StatGuess, StatQuestion

__all__ = ()


def __dir__():
    return __all__


User = get_user_model()


@admin.register(StatQuestion)
class StatQuestionAdmin(admin.ModelAdmin):
    list_display = (
        StatQuestion.title.field.name,
        StatQuestion.prompt.field.name,
        StatQuestion.actual_percent.field.name,
        StatQuestion.is_published.field.name,
        StatQuestion.order.field.name,
    )
    list_editable = (
        StatQuestion.actual_percent.field.name,
        StatQuestion.is_published.field.name,
        StatQuestion.order.field.name,
    )
    list_filter = (StatQuestion.is_published.field.name,)
    search_fields = (
        StatQuestion.title.field.name,
        StatQuestion.prompt.field.name,
        StatQuestion.source.field.name,
    )


@admin.register(StatGuess)
class StatGuessAdmin(admin.ModelAdmin):
    list_display = (
        StatGuess.user.field.name,
        StatGuess.kind.field.name,
        StatGuess.target_id.field.name,
        StatGuess.guess.field.name,
        StatGuess.actual.field.name,
        StatGuess.created_at.field.name,
    )
    list_filter = (StatGuess.kind.field.name,)
    search_fields = (
        f'{StatGuess.user.field.name}__{User.username.field.name}',
    )
