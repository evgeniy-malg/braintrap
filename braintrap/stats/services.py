__all__ = ('get_leaderboards_context', 'get_spy_room_context')

from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Q

from stats.models import StatGuess, StatQuestion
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


def _build_questions_pool():
    questions = []

    for item in StatQuestion.objects.filter(is_published=True):
        questions.append(
            {
                'key': f'{StatGuess.Kind.LIFE}:{item.id}',
                'kind': StatGuess.Kind.LIFE,
                'target_id': item.id,
                'badge': 'Статистика из жизни',
                'short_title': item.title or item.prompt,
                'prompt': item.prompt,
                'hint': item.hint,
                'actual': item.actual_percent,
                'sample_size': item.source or 'Данные опросов и исследований',
            },
        )

    return questions


def get_spy_room_context(current_user, selected_key=None):
    questions = _build_questions_pool()

    my_guesses_qs = StatGuess.objects.filter(user=current_user)
    my_guesses_map = {f'{g.kind}:{g.target_id}': g for g in my_guesses_qs}

    for q in questions:
        q['user_guess'] = my_guesses_map.get(q['key'])

    current_q = None

    if selected_key:
        current_q = next(
            (q for q in questions if q['key'] == selected_key),
            None,
        )

    if current_q is None:
        current_q = next(
            (q for q in questions if q['user_guess'] is None),
            questions[0] if questions else None,
        )

    friend_ids = set(
        Friendship.objects.filter(user=current_user).values_list(
            'friend_id',
            flat=True,
        ),
    )

    question_results = []

    if current_q and current_q['user_guess']:
        all_q_guesses = StatGuess.objects.filter(
            kind=current_q['kind'],
            target_id=current_q['target_id'],
        ).select_related('user')
        actual = current_q['actual']

        for g in all_q_guesses:
            diff = abs(g.guess - actual)
            question_results.append(
                {
                    'username': g.user.username,
                    'guess': g.guess,
                    'diff': diff,
                    'is_me': g.user_id == current_user.id,
                    'is_friend': g.user_id in friend_ids,
                },
            )

        question_results.sort(key=lambda x: (x['diff'], -x['is_me']))

    leaderboard = []
    all_guesses = StatGuess.objects.select_related('user')
    by_user = {}

    for g in all_guesses:
        if g.user_id == current_user.id or g.user_id in friend_ids:
            entry = by_user.setdefault(
                g.user_id,
                {
                    'username': g.user.username,
                    'is_me': g.user_id == current_user.id,
                    'errors': [],
                },
            )
            entry['errors'].append(abs(g.guess - g.actual))

    for entry in by_user.values():
        avg_err = round(sum(entry['errors']) / len(entry['errors']), 1)
        leaderboard.append(
            {
                'username': entry['username'],
                'is_me': entry['is_me'],
                'count': len(entry['errors']),
                'avg_error': avg_err,
            },
        )

    leaderboard.sort(key=lambda x: (x['avg_error'], -x['count']))

    answered_count = len(my_guesses_map)
    total_questions = len(questions)

    return {
        'questions': questions,
        'current_q': current_q,
        'question_results': question_results,
        'leaderboard': leaderboard,
        'answered_count': answered_count,
        'total_questions': total_questions,
    }


def __dir__():
    return __all__
