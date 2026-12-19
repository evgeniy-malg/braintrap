__all__ = ()

import django.shortcuts

from traps import models as traps_models


def __dir__():
    return __all__


def traps_list(request):
    traps = traps_models.Trap.objects.all()
    context = {
        'traps': traps,
    }

    return django.shortcuts.render(request, 'traps/list.html', context)
