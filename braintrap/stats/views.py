__all__ = ('get_rank', 'profile_view')

from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render
from django.urls import reverse

from cases.models import Option, Verdict
from stats.services import get_leaderboards_context
from traps.models import Trap
from users.models import UserInvite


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
    verdicts = Verdict.objects.filter(user=user)

    total_count = verdicts.count()
    solved_count = verdicts.filter(option__is_correct=True).count()
    accuracy = round(solved_count / total_count * 100) if total_count else 0

    solved_case_ids = verdicts.values_list('case_id', flat=True)

    shown_qs = (
        Option.objects.filter(case_id__in=solved_case_ids, trap__isnull=False)
        .values('trap_id')
        .annotate(shown=Count('id'))
    )
    shown_by_trap = {row['trap_id']: row['shown'] for row in shown_qs}

    caught_qs = (
        verdicts.filter(option__trap__isnull=False)
        .values('option__trap_id')
        .annotate(caught=Count('id'))
    )
    caught_by_trap = {
        row['option__trap_id']: row['caught'] for row in caught_qs
    }

    trap_stats = []
    for trap in Trap.objects.all():
        shown = shown_by_trap.get(trap.id, 0)
        caught = caught_by_trap.get(trap.id, 0)
        resistance = round((1 - caught / shown) * 100) if shown else 0
        trap_stats.append(
            {
                'name': trap.name,
                'shown': shown,
                'caught': caught,
                'resistance': resistance,
            },
        )

    context = {
        'callsign': user.username,
        'rank': get_rank(solved_count),
        'solved_count': solved_count,
        'total_count': total_count,
        'accuracy': accuracy,
        'trap_stats': trap_stats,
    }

    invite, _ = UserInvite.objects.get_or_create(user=user)
    invite_url = request.build_absolute_uri(
        reverse('users:accept_invite', kwargs={'code': invite.code}),
    )

    context = {
        'callsign': user.username,
        'rank': get_rank(solved_count),
        'solved_count': solved_count,
        'total_count': total_count,
        'accuracy': accuracy,
        'trap_stats': trap_stats,
        'invite_url': invite_url,
        **get_leaderboards_context(user, limit=10),
    }

    return render(request, 'stats/profile.html', context)


def __dir__():
    return __all__
