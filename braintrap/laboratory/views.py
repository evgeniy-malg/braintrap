__all__ = (
    'laboratory',
    'illusion',
    'illusion_detail',
)

import django.http
from django.shortcuts import redirect, render
import django.urls
from laboratory.forms import AnswerForm
from laboratory.models import Illusion, IllusionAnswer


def __dir__():
    return __all__


def laboratory(request):
    return render(request, 'laboratory/laboratory.html')


def illusion(request):
    template = 'laboratory/list.html'
    illusions = Illusion.objects.filter(is_published=True).order_by('id')
    wrong = []
    correct = []
    if request.user.is_authenticated:
        answers = request.user.answer
        correct = answers.filter(option__is_correct=True).values_list(
            'illusion_id',
            flat=True,
        )
        wrong = answers.filter(option__is_correct=False).values_list(
            'illusion_id',
            flat=True,
        )

    context = {
        'correct': list(correct),
        'wrong': list(wrong),
        'illusions': illusions,
    }
    return render(request, template, context)


def illusion_detail(request, pk):
    template = 'laboratory/detail.html'
    context = {
        'answer': None,
        'form': None,
        'illusion': None,
    }
    illusions = (
        Illusion.objects.filter(is_published=True)
        .prefetch_related('option__illusion')
        .only(
            'image',
            'id',
        )
    )
    illusion = django.shortcuts.get_object_or_404(
        illusions,
        pk=pk,
    )
    context['illusion'] = illusion

    if not request.user.is_authenticated:
        return render(request, template, context)

    answer = (
        IllusionAnswer.objects.filter(
            user__id=request.user.id,
            illusion__id=pk,
        )
        .select_related('option__illusion')
        .first()
    )
    context['answer'] = answer
    form = AnswerForm(illusion=illusion)
    context['form'] = form
    # print(form.is_valid())
    # print(form.errors, form.is_bound)
    # print(form.fields["option"])
    # print(form.data, dir(form.fields["option"]))
    if request.method == 'POST' and form.is_valid():
        answer = form.save(commit=False)
        answer.user = request.user
        answer.illusion = illusion
        answer.save()
        # print(answer.user, answer.illusion)

        form = AnswerForm(request.POST, illusion=illusion)
        context['form'] = form
        return redirect(
            django.urls.reverse_lazy(
                'laboratory:illusion_detail',
                args=[illusion.pk],
            ),
        )

    return render(request, template, context)
