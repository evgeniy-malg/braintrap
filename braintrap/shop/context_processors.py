__all__ = ('look',)

from django.utils.functional import SimpleLazyObject

from shop.services import get_balance, get_look


def __dir__():
    return __all__


def look(request):
    if not request.user.is_authenticated:
        return {}

    user = request.user
    return {
        'look': SimpleLazyObject(lambda: get_look(user)),
        'xp': SimpleLazyObject(lambda: get_balance(user)),
    }
