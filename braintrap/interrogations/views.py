from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from interrogations.models import (
    Interrogation,
    Step,
    StepAnswer,
    StepAttempt,
)

__all__ = ('interrogation_detail', 'interrogation_list')


def __dir__():
    return __all__


def get_answers(user):
    tries = StepAnswer.tries.rel.name
    return (
        StepAnswer.objects.filter(user=user)
        .select_related(StepAnswer.step.field.name)
        .prefetch_related(f'{tries}__{StepAttempt.option.field.name}')
    )


def interrogation_list(request):
    interrogations = list(
        Interrogation.objects.filter(is_published=True).annotate(
            suspects_count=Count(
                Interrogation.suspects.rel.name,
                distinct=True,
            ),
            steps_count=Count(Interrogation.steps.rel.name, distinct=True),
        ),
    )

    progress = {}
    if request.user.is_authenticated:
        for answer in get_answers(request.user):
            item = progress.setdefault(
                answer.step.interrogation_id,
                {'points': 0, 'done': 0},
            )
            item['points'] += answer.points
            if answer.is_finished:
                item['done'] += 1

    for interrogation in interrogations:
        item = progress.get(interrogation.id, {'points': 0, 'done': 0})
        interrogation.points = item['points']
        interrogation.done = item['done']
        interrogation.max_points = (
            interrogation.steps_count * StepAnswer.FULL_POINTS
        )

    context = {'interrogations': interrogations}
    return render(request, 'interrogations/list.html', context)


def get_next_interrogation(user, interrogation):
    finished = {}
    for answer in get_answers(user):
        if answer.is_finished:
            key = answer.step.interrogation_id
            finished[key] = finished.get(key, 0) + 1

    candidates = Interrogation.objects.filter(is_published=True)
    candidates = candidates.exclude(pk=interrogation.pk)
    candidates = candidates.annotate(
        steps_count=Count(Interrogation.steps.rel.name),
    ).order_by(Interrogation.id.field.name)
    unfinished = [
        item
        for item in candidates
        if finished.get(item.id, 0) < item.steps_count
    ]
    later = [item for item in unfinished if item.id > interrogation.id]
    if later:
        return later[0]

    return unfinished[0] if unfinished else None


def interrogation_detail(request, pk):
    steps_name = Interrogation.steps.rel.name
    interrogation = get_object_or_404(
        Interrogation.objects.prefetch_related(
            Interrogation.suspects.rel.name,
            Interrogation.evidence.rel.name,
            f'{steps_name}__{Step.options.rel.name}',
        ),
        pk=pk,
        is_published=True,
    )
    steps = list(interrogation.steps.all())

    answers = {}
    if request.user.is_authenticated:
        user_answers = get_answers(request.user).filter(step__in=steps)
        answers = {answer.step_id: answer for answer in user_answers}

    rows = []
    current = None
    for step in steps:
        answer = answers.get(step.id)
        if answer and answer.is_finished:
            state = 'done'
        elif current is None:
            state = 'current'
            current = step
        else:
            state = 'locked'

        rows.append({'step': step, 'answer': answer, 'state': state})

    if request.method == 'POST':
        option_id = request.POST.get('option', '')
        if request.user.is_authenticated and current and option_id.isdigit():
            option = current.options.filter(pk=option_id).first()
            if option:
                answer, _ = StepAnswer.objects.get_or_create(
                    user=request.user,
                    step=current,
                )
                StepAttempt.objects.get_or_create(answer=answer, option=option)

        url = reverse('interrogations:detail', args=[pk])
        anchor = f'#step-{current.number}' if current else ''
        return redirect(f'{url}{anchor}')

    current_answer = answers.get(current.id) if current else None
    is_finished = bool(steps) and current is None

    context = {
        'interrogation': interrogation,
        'rows': rows,
        'crossed': current_answer.wrong_option_ids if current_answer else (),
        'total_points': sum(answer.points for answer in answers.values()),
        'max_points': len(steps) * StepAnswer.FULL_POINTS,
        'is_finished': is_finished,
    }
    if is_finished:
        context['next_interrogation'] = get_next_interrogation(
            request.user,
            interrogation,
        )

    return render(request, 'interrogations/detail.html', context)
