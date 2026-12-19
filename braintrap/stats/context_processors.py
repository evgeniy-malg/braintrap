__all__ = ('rank',)

from django.utils.functional import SimpleLazyObject

from stats.services import get_rank_info, get_solved_count


def __dir__():
    return __all__


def rank(request):
    if not request.user.is_authenticated:
        return {}

    user = request.user
    info = SimpleLazyObject(lambda: get_rank_info(get_solved_count(user)))
    return {
        'user_rank': SimpleLazyObject(lambda: info['user_rank']),
        'rank_progress': SimpleLazyObject(lambda: info['rank_progress']),
        'next_rank': SimpleLazyObject(lambda: info['next_rank']),
        'cases_left': SimpleLazyObject(lambda: info['cases_left']),
    }
