__all__ = ('profile_view', 'spy_room_view')

from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.shortcuts import redirect, render
from django.urls import reverse

from cases.models import Confidence, Option, Verdict
from stats.models import StatGuess, StatQuestion
from stats.schemas import TrapStat
from stats.services import (
    get_leaderboards_context,
    get_rank,
    get_solved_count,
    get_spy_room_context,
)
from traps.models import Trap
from users.models import UserInvite


def __dir__():
    return __all__


@login_required
def profile_view(request):
    user = request.user
    verdicts = Verdict.objects.filter(user=user)

    total_count = verdicts.count()
    solved_count = get_solved_count(user)
    accuracy = round(solved_count / total_count * 100) if total_count else 0

    option = Confidence.option.field.name
    trap_id = f'{option}__{Option.trap.field.attname}'
    conf_qs = (
        Confidence.objects.filter(
            verdict__user=user,
            option__trap__isnull=False,
        )
        .values(trap_id)
        .annotate(
            avg_conf=Avg(Confidence.value.field.name),
            shown=Count(Confidence.id.field.name),
        )
    )
    stats_by_trap = {row[trap_id]: row for row in conf_qs}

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
        'show_radar': len(trap_stats) >= 3,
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

        if kind == StatGuess.Kind.LIFE and target_id and target_id.isdigit():
            target_id_int = int(target_id)
            question = StatQuestion.objects.filter(
                id=target_id_int,
                is_published=True,
            ).first()

            if question is not None:
                try:
                    guess_val = max(0, min(100, int(raw_guess)))
                except ValueError:
                    guess_val = 50

                StatGuess.objects.get_or_create(
                    user=request.user,
                    kind=kind,
                    target_id=target_id_int,
                    defaults={
                        'guess': guess_val,
                        'actual': question.actual_percent,
                    },
                )

            return redirect(
                f"{reverse('stats:room')}?q={kind}:{target_id_int}#question",
            )

    context = get_spy_room_context(request.user, selected_key=selected_key)
    return render(request, 'stats/room.html', context)
