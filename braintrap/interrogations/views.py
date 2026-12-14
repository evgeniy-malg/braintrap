from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from interrogations.models import Interrogation, StepAnswer

__all__ = ('interrogation_detail', 'interrogation_list')


def __dir__():
    return __all__


def interrogation_list(request):
    interrogations = list(
        Interrogation.objects.filter(is_published=True).annotate(
            suspects_count=Count('suspects', distinct=True),
            steps_count=Count('steps', distinct=True),
        ),
    )

    progress = {}
    if request.user.is_authenticated:
        answers = StepAnswer.objects.filter(user=request.user).select_related(
            'step',
        )
        for answer in answers:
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


def interrogation_detail(request, pk):
    interrogation = get_object_or_404(
        Interrogation.objects.prefetch_related(
            'suspects',
            'evidence',
            'steps__options',
        ),
        pk=pk,
        is_published=True,
    )
    steps = list(interrogation.steps.all())

    answers = {}
    if request.user.is_authenticated:
        user_answers = StepAnswer.objects.filter(
            user=request.user,
            step__in=steps,
        )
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

    session_key = f'wrong_option_{current.id}' if current else ''

    if request.method == 'POST':
        option_id = request.POST.get('option', '')
        if request.user.is_authenticated and current and option_id.isdigit():
            option = current.options.filter(pk=option_id).first()
            if option:
                answer, _ = StepAnswer.objects.get_or_create(
                    user=request.user,
                    step=current,
                )
                answer.attempts += 1
                answer.is_solved = option.is_correct
                answer.save()
                if not option.is_correct:
                    request.session[session_key] = option.id

        return redirect('interrogations:detail', pk=pk)

    context = {
        'interrogation': interrogation,
        'rows': rows,
        'wrong_option_id': request.session.get(session_key),
        'total_points': sum(answer.points for answer in answers.values()),
        'max_points': len(steps) * StepAnswer.FULL_POINTS,
        'is_finished': bool(steps) and current is None,
    }
    return render(request, 'interrogations/detail.html', context)
