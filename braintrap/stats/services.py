__all__ = ('get_leaderboards_context', 'get_spy_room_context')

from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Q

from stats.models import StatGuess, StatQuestion
from stats.schemas import Guess, Question
from users.models import Friendship

User = get_user_model()


def _build_board(users_qs, current_user, category, limit=10):
    annotated = users_qs.annotate(
        total_verdicts=Count('verdicts', distinct=True),
        solved_count=Count(
            'verdicts',
            filter=Q(verdicts__option__is_correct=True),
            distinct=True,
        ),
        avg_confidence=Avg('id') * 0,
    ).filter(total_verdicts__gt=0)

    rows = []
    for u in annotated:
        accuracy = (
            round(u.solved_count / u.total_verdicts * 100)
            if u.total_verdicts
            else 0
        )
        rows.append(
            {
                'id': u.id,
                'username': u.username,
                'solved_count': u.solved_count,
                'total_verdicts': u.total_verdicts,
                'accuracy': accuracy,
                'confidence': round(u.avg_confidence or 0),
                'is_me': current_user.is_authenticated
                and u.id == current_user.id,
            },
        )

    if category == 'accuracy':
        rows.sort(
            key=lambda x: (x['accuracy'], x['solved_count']),
            reverse=True,
        )
    elif category == 'solved':
        rows.sort(
            key=lambda x: (x['solved_count'], x['accuracy']),
            reverse=True,
        )
    elif category == 'confidence':
        rows.sort(
            key=lambda x: (x['confidence'], x['accuracy']),
            reverse=True,
        )

    for idx, row in enumerate(rows, start=1):
        row['place'] = idx

    my_entry = next((r for r in rows if r['is_me']), None)
    top_rows = rows[:limit]

    if my_entry and my_entry['place'] > limit:
        top_rows.append(my_entry)

    return top_rows


def get_leaderboards_context(user, limit=10):
    all_users = User.objects.filter(is_active=True)

    friends_list = []
    if user.is_authenticated:
        friend_ids = list(
            Friendship.objects.filter(user=user).values_list(
                'friend_id',
                flat=True,
            ),
        )
        friends_list = list(
            User.objects.filter(id__in=friend_ids).order_by('username'),
        )
        friends_and_me = User.objects.filter(id__in=[*friend_ids, user.id])
    else:
        friends_and_me = User.objects.none()

    boards = {
        'global': {
            'accuracy': _build_board(all_users, user, 'accuracy', limit),
            'solved': _build_board(all_users, user, 'solved', limit),
            'confidence': _build_board(all_users, user, 'confidence', limit),
        },
        'friends': {
            'accuracy': _build_board(friends_and_me, user, 'accuracy', limit),
            'solved': _build_board(friends_and_me, user, 'solved', limit),
            'confidence': _build_board(
                friends_and_me,
                user,
                'confidence',
                limit,
            ),
        },
    }

    return {
        'leaderboards': boards,
        'friends_list': friends_list,
    }


def get_spy_room_context(current_user, selected_key=None):
    guesses = {
        row.target_id: Guess.model_validate(row)
        for row in StatGuess.objects.filter(
            user=current_user,
            kind=StatGuess.Kind.LIFE,
        )
    }

    questions = []
    for item in StatQuestion.objects.filter(is_published=True):
        question = Question.model_validate(item)
        question.user_guess = guesses.get(question.target_id)
        questions.append(question)

    published_keys = {q.key for q in questions}

    answered_count = sum(1 for q in questions if q.user_guess is not None)
    total_questions = len(questions)
    next_q = next(
        (q for q in questions if q.user_guess is None),
        None,
    )
    all_answered = bool(questions) and next_q is None

    my_errors = [
        q.user_guess.error for q in questions if q.user_guess is not None
    ]
    my_avg_error = (
        round(sum(my_errors) / len(my_errors), 2) if my_errors else None
    )

    current_q = None

    if selected_key:
        current_q = next(
            (q for q in questions if q.key == selected_key),
            None,
        )

    if current_q is None:
        current_q = next_q or (questions[0] if questions else None)

    friend_ids = set(
        Friendship.objects.filter(user=current_user).values_list(
            'friend_id',
            flat=True,
        ),
    )

    question_results = []

    if current_q and current_q.user_guess:
        all_q_guesses = StatGuess.objects.filter(
            kind=current_q.kind,
            target_id=current_q.target_id,
        ).select_related('user')

        for g in all_q_guesses:
            guess = Guess.model_validate(g)
            question_results.append(
                {
                    'username': g.user.username,
                    'guess': guess.guess,
                    'diff': guess.error,
                    'is_me': g.user_id == current_user.id,
                    'is_friend': g.user_id in friend_ids,
                },
            )

        question_results.sort(key=lambda x: (x['diff'], -x['is_me']))

    leaderboard = []
    all_guesses = StatGuess.objects.select_related('user')
    by_user = {}

    for g in all_guesses:

        if f'{g.kind}:{g.target_id}' not in published_keys:
            continue

        if g.user_id == current_user.id or g.user_id in friend_ids:
            entry = by_user.setdefault(
                g.user_id,
                {
                    'username': g.user.username,
                    'is_me': g.user_id == current_user.id,
                    'errors': [],
                },
            )
            entry['errors'].append(Guess.model_validate(g).error)

    for entry in by_user.values():
        exact_avg = sum(entry['errors']) / len(entry['errors'])
        leaderboard.append(
            {
                'username': entry['username'],
                'is_me': entry['is_me'],
                'count': len(entry['errors']),
                'avg_error': round(exact_avg, 2),
                '_exact_error': exact_avg,
            },
        )

    leaderboard.sort(key=lambda x: (x['_exact_error'], -x['count']))

    for row in leaderboard:
        row.pop('_exact_error', None)

    return {
        'questions': questions,
        'current_q': current_q,
        'next_q': next_q,
        'all_answered': all_answered,
        'question_results': question_results,
        'leaderboard': leaderboard,
        'answered_count': answered_count,
        'total_questions': total_questions,
        'my_avg_error': my_avg_error,
    }


def __dir__():
    return __all__
