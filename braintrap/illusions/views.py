from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

from illusions.forms import AnswerForm
from illusions.models import Illusion, IllusionAnswer

__all__ = ('illusion_detail', 'illusion_list')


def __dir__():
    return __all__


def illusion_list(request):
    illusions = Illusion.objects.filter(is_published=True)
    correct = set()
    wrong = set()
    if request.user.is_authenticated:
        answers = IllusionAnswer.objects.filter(user=request.user)
        for illusion_id, is_correct in answers.values_list(
            'illusion_id',
            'option__is_correct',
        ):
            if is_correct:
                correct.add(illusion_id)
            else:
                wrong.add(illusion_id)

    context = {'illusions': illusions, 'correct': correct, 'wrong': wrong}
    return render(request, 'illusions/list.html', context)


def illusion_detail(request, pk):
    illusion = get_object_or_404(
        Illusion.objects.filter(is_published=True).prefetch_related(
            'options',
        ),
        pk=pk,
    )
    context = {'illusion': illusion}
    if not request.user.is_authenticated:
        return render(request, 'illusions/detail.html', context)

    answer = (
        IllusionAnswer.objects.filter(user=request.user, illusion=illusion)
        .select_related('option')
        .first()
    )
    data = request.POST if request.method == 'POST' else None
    form = AnswerForm(data, illusion=illusion)

    if answer is None and form.is_valid():
        answer = form.save(commit=False)
        answer.user = request.user
        answer.illusion = illusion
        try:
            answer.save()
        except IntegrityError:
            pass

        return redirect('illusions:detail', pk=illusion.pk)

    context['answer'] = answer
    context['form'] = form
    return render(request, 'illusions/detail.html', context)
