__all__ = ('home',)

from django.shortcuts import render
from django.utils import timezone

from cases.models import Case, Verdict
from stats.services import get_leaderboards_context
from traps.models import Trap


def home(request):
    cases = Case.objects.filter(is_published=True).order_by('id')
    cases_count = cases.count()

    case_of_day = None
    if cases_count:
        index = timezone.localdate().toordinal() % cases_count
        case_of_day = cases.select_related('category')[index]

    context = {
        'traps_count': Trap.objects.count(),
        'cases_count': cases_count,
        'case_of_day': case_of_day,
        **get_leaderboards_context(request.user, limit=5),
    }

    if request.user.is_authenticated:
        context['day_verdict'] = (
            Verdict.objects.filter(user=request.user, case=case_of_day)
            .select_related('option')
            .first()
        )

    return render(request, 'homepage/main.html', context)


def __dir__():
    return __all__
