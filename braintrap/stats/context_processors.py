__all__ = ('rank',)

from cases.models import Verdict
from stats.views import get_rank


def __dir__():
    return __all__


def rank(request):
    if not request.user.is_authenticated:
        return {}

    solved_count = Verdict.objects.filter(
        user=request.user,
        option__is_correct=True,
    ).count()
    return {'user_rank': get_rank(solved_count)}
