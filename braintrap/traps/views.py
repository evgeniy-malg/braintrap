__all__ = ()

from django.contrib.auth.decorators import login_required
import django.shortcuts

from traps import models as traps_models


def __dir__():
    return __all__


@login_required
def traps_list(request):
    traps = traps_models.Trap.objects.all()
    context = {
        'traps': traps,
    }

    return django.shortcuts.render(request, 'traps/list.html', context)
