from django.shortcuts import redirect
from django.views.generic import DetailView, ListView

from cases.forms import VerdictForm
from cases.models import Case, Category, Verdict

__all__ = ('CaseDetailView', 'CaseListView')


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
        correct = []
        wrong = []
        if self.request.user.is_authenticated:
            verdicts = self.request.user.verdicts
            correct = verdicts.filter(option__is_correct=True).values_list(
                'case_id',
                flat=True,
            )
            wrong = verdicts.filter(option__is_correct=False).values_list(
                'case_id',
                flat=True,
            )

        context['correct'] = list(correct)
        context['wrong'] = list(wrong)
        context['categories'] = Category.objects.all()
        context['current'] = self.get_current_category()
        return context


class CaseDetailView(DetailView):
    template_name = 'cases/detail.html'
    context_object_name = 'case'

    def get_queryset(self):
        return (
            Case.objects.filter(is_published=True)
            .select_related('category')
            .prefetch_related('options__trap')
        )

    def get_verdict(self):
        if not self.request.user.is_authenticated:
            return None

        return (
            Verdict.objects.filter(user=self.request.user, case=self.object)
            .select_related('option__trap')
            .first()
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        verdict = self.get_verdict()
        context['verdict'] = verdict
        if verdict is None and 'form' not in context:
            context['form'] = VerdictForm(case=self.object)

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if not request.user.is_authenticated or self.get_verdict():
            return redirect('cases:detail', pk=self.object.pk)

        form = VerdictForm(request.POST, case=self.object)
        if form.is_valid():
            verdict = form.save(commit=False)
            verdict.user = request.user
            verdict.case = self.object
            verdict.save()
            return redirect('cases:detail', pk=self.object.pk)

        return self.render_to_response(self.get_context_data(form=form))
