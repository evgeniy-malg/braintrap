__all__ = ('rank',)

from django.utils.functional import SimpleLazyObject

from cases.models import Verdict
from stats.views import get_rank

RANKS = (
    (0, 'Стажёр'),
    (3, 'Следователь'),
    (7, 'Детектив'),
    (15, 'Шерлок'),
)


def __dir__():
    return __all__


def get_rank_info(user):
    solved_count = Verdict.objects.filter(
        user=user,
        option__is_correct=True,
    ).count()

    info = {
        'user_rank': get_rank(solved_count),
        'rank_progress': 100,
        'next_rank': '',
    }
    for (start, _), (end, next_name) in zip(RANKS, RANKS[1:]):
        if solved_count < end:
            info['rank_progress'] = round(
                (solved_count - start) / (end - start) * 100,
            )
            info['next_rank'] = next_name
            break

    return info


def rank(request):
    if not request.user.is_authenticated:
        return {}

    user = request.user
    info = SimpleLazyObject(lambda: get_rank_info(user))
    return {
        'user_rank': SimpleLazyObject(lambda: info['user_rank']),
        'rank_progress': SimpleLazyObject(lambda: info['rank_progress']),
        'next_rank': SimpleLazyObject(lambda: info['next_rank']),
    }
