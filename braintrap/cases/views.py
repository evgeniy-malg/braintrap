from django.views.generic import ListView

from cases.models import Case

__all__ = ('CaseListView',)


def __dir__():
    return __all__


class CaseListView(ListView):
    template_name = 'cases/list.html'
    context_object_name = 'cases'

    def get_queryset(self):
        return Case.objects.filter(is_published=True).order_by('id')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        solved = []
        if self.request.user.is_authenticated:
            solved = self.request.user.verdicts.values_list(
                'case_id',
                flat=True,
            )

        context['solved'] = list(solved)
        return context
