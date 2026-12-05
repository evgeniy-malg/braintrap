from django.views.generic import ListView

from cases.models import Case, Category

__all__ = ('CaseListView',)


def __dir__():
    return __all__


class CaseListView(ListView):
    template_name = 'cases/list.html'
    context_object_name = 'cases'

    def get_current_category(self):
        category = self.request.GET.get('category', '')
        if category.isdigit():
            return int(category)

        return None

    def get_queryset(self):
        cases = (
            Case.objects.filter(is_published=True)
            .select_related('category')
            .order_by('id')
        )
        current = self.get_current_category()
        if current:
            cases = cases.filter(category_id=current)

        return cases

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        solved = []
        if self.request.user.is_authenticated:
            solved = self.request.user.verdicts.values_list(
                'case_id',
                flat=True,
            )

        context['solved'] = list(solved)
        context['categories'] = Category.objects.all()
        context['current'] = self.get_current_category()
        return context
