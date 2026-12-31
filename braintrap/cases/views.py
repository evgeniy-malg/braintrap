from django.db import IntegrityError
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import DetailView, ListView

from cases.forms import ConfidenceForm
from cases.models import Case, Category, Confidence, Option, Verdict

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
        cases = Case.objects.published().order_by(Case.id.field.name)
        cases = cases.select_related(Case.category.field.name)
        current = self.get_current_category()
        if current:
            cases = cases.filter(category_id=current)

        return cases

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        correct = set()
        wrong = set()
        if self.request.user.is_authenticated:
            option = Verdict.option.field.name
            results = Verdict.objects.filter(
                user=self.request.user,
                case__in=context['cases'],
            ).values_list(
                Verdict.case.field.attname,
                f'{option}__{Option.is_correct.field.name}',
            )

            for case_id, is_correct in results:
                if is_correct:
                    correct.add(case_id)
                else:
                    wrong.add(case_id)

        context['correct'] = correct
        context['wrong'] = wrong
        context['categories'] = Category.objects.all()
        context['current'] = self.get_current_category()
        return context


class CaseDetailView(DetailView):
    template_name = 'cases/detail.html'
    context_object_name = 'case'

    def get_queryset(self):
        return (
            Case.objects.published()
            .select_related(Case.category.field.name)
            .prefetch_related(Case.options.rel.name)
        )

    def get_verdict(self):
        if not self.request.user.is_authenticated:
            return None

        option = Verdict.option.field.name
        confidences = Verdict.confidences.rel.name
        verdicts = Verdict.objects.filter(
            user=self.request.user,
            case=self.object,
        ).select_related(f'{option}__{Option.trap.field.name}')
        return verdicts.prefetch_related(
            f'{confidences}__{Confidence.option.field.name}',
        ).first()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        verdict = self.get_verdict()
        context['verdict'] = verdict
        if verdict is None and 'form' not in context:
            context['form'] = ConfidenceForm(case=self.object)

        if verdict:
            context['next_case'] = self.get_next_case()

        return context

    def get_next_case(self):
        cases = Case.objects.published().exclude(pk=self.object.pk)
        cases = cases.exclude(verdicts__user=self.request.user)
        cases = cases.order_by(Case.id.field.name)
        return cases.filter(pk__gt=self.object.pk).first() or cases.first()

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if not request.user.is_authenticated or self.get_verdict():
            return redirect('cases:detail', pk=self.object.pk)

        form = ConfidenceForm(request.POST, case=self.object)
        if form.is_valid():
            try:
                form.save(request.user, self.object)
            except IntegrityError:
                if not self.get_verdict():
                    raise

            url = reverse('cases:detail', args=[self.object.pk])
            return redirect(f'{url}#result')

        return self.render_to_response(self.get_context_data(form=form))
