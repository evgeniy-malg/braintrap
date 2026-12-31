__all__ = ('home',)

from django.shortcuts import render
from django.utils import timezone

from cases.models import Case, Verdict
from stats.services import get_leaderboards_context


def __dir__():
    return __all__


def home(request):
    cases = Case.objects.published().order_by(Case.id.field.name)
    cases_count = cases.count()

    case_of_day = None
    if cases_count:
        index = timezone.localdate().toordinal() % cases_count
        cases = cases.select_related(Case.category.field.name)
        case_of_day = cases[index]

    context = {
        'case_of_day': case_of_day,
        **get_leaderboards_context(request.user, limit=5),
    }

    if request.user.is_authenticated:
        context['day_verdict'] = (
            Verdict.objects.filter(user=request.user, case=case_of_day)
            .select_related(Verdict.option.field.name)
            .first()
        )

    return render(request, 'homepage/main.html', context)
