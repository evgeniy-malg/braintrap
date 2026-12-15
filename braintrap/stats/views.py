__all__ = ('get_rank', 'profile_view', 'spy_room_view')

from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.shortcuts import redirect, render
from django.urls import reverse

from cases.models import Confidence, Verdict
from stats.models import StatGuess
from stats.schemas import TrapStat
from stats.services import get_leaderboards_context, get_spy_room_context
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

    conf_qs = (
        Confidence.objects.filter(
            verdict__user=user,
            option__trap__isnull=False,
        )
        .values('option__trap_id')
        .annotate(
            avg_conf=Avg('value'),
            shown=Count('id'),
        )
    )
    stats_by_trap = {row['option__trap_id']: row for row in conf_qs}

    trap_stats = []

    for trap in Trap.objects.all():
        row = stats_by_trap.get(trap.id)
        shown = row['shown'] if row else 0
        pull = (
            round(row['avg_conf'])
            if row and row['avg_conf'] is not None
            else 0
        )
        stat = TrapStat(name=trap.name, shown=shown, pull=pull)
        trap_stats.append(stat.model_dump(mode='json'))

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


@login_required
def spy_room_view(request):
    selected_key = request.GET.get('q')

    if request.method == 'POST':
        kind = request.POST.get('kind')
        target_id = request.POST.get('target_id')
        raw_guess = request.POST.get('guess', '50')

        allowed_kinds = {
            StatGuess.Kind.LIFE,
            StatGuess.Kind.CASE_SOLVED,
            StatGuess.Kind.TRAP_CAUGHT,
        }

        if kind in allowed_kinds and target_id and target_id.isdigit():
            try:
                guess_val = max(0, min(100, int(raw_guess)))
            except ValueError:
                guess_val = 50

            key = f'{kind}:{target_id}'
            temp_ctx = get_spy_room_context(request.user, selected_key=key)
            q_obj = temp_ctx['current_q']

            if q_obj and q_obj['key'] == key:
                StatGuess.objects.get_or_create(
                    user=request.user,
                    kind=kind,
                    target_id=int(target_id),
                    defaults={
                        'guess': guess_val,
                        'actual': q_obj['actual'],
                    },
                )

            return redirect(f"{reverse('stats:room')}?q={key}")

    context = get_spy_room_context(request.user, selected_key=selected_key)
    return render(request, 'stats/room.html', context)


def __dir__():
    return __all__
