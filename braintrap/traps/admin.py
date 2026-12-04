from django.contrib import admin

from traps.models import Trap

__all__ = ()


def __dir__():
    return __all__


@admin.register(Trap)
class TrapAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
