__all__ = ()

import django.shortcuts


def __dir__():
    return __all__


def start(request):
    template = "main.html"
    print(template)
    return django.shortcuts.render(request, template)
