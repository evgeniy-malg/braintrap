__all__ = ('get_rank', 'profile_view')

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from cases.models import Verdict


def get_rank(solved_count: int) -> str:

    if solved_count >= 15:
        return 'Шерлок'

    if solved_count >= 7:
        return 'Детектив'

    if solved_count >= 3:
        return 'Следователь'

    return 'Стажёр'


@login_required
def profile_view(request):
    user = request.user
    solved_count = Verdict.objects.filter(
        user=user,
        option__is_correct=True,
    ).count()

    context = {
        'callsign': user.username,
        'rank': get_rank(solved_count),
        'solved_count': solved_count,
    }
    return render(request, 'users/profile.html', context)

import django.shortcuts


def __dir__():
    return __all__


def start(request):
    template = 'main.html'
    print(template)
    return django.shortcuts.render(request, template)
