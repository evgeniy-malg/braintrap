from django.contrib import admin

from stats.models import StatGuess, StatQuestion

__all__ = ()


def __dir__():
    return __all__


@admin.register(StatQuestion)
class StatQuestionAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'prompt',
        'actual_percent',
        'is_published',
        'order',
    )
    list_editable = ('actual_percent', 'is_published', 'order')
    list_filter = ('is_published',)
    search_fields = ('title', 'prompt', 'source')


@admin.register(StatGuess)
class StatGuessAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'kind',
        'target_id',
        'guess',
        'actual',
        'created_at',
    )
    list_filter = ('kind',)
    search_fields = ('user__username',)
