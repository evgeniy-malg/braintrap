__all__ = (
    'get_leaderboards_context',
    'get_rank',
    'get_rank_info',
    'get_solved_count',
    'get_spy_room_context',
)

from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Q

from cases.models import Verdict
from shop.services import get_looks
from stats.models import StatGuess, StatQuestion
from stats.schemas import players_adapter
from users.models import Friendship


def __dir__():
    return __all__


User = get_user_model()

RANKS = (
    (0, 'Стажёр'),
    (5, 'Следователь'),
    (12, 'Детектив'),
    (20, 'Инспектор'),
    (27, 'Шерлок'),
)

SORT_KEYS = {
    'accuracy': lambda p: (p.accuracy, p.solved_count, -p.user_id),
    'solved': lambda p: (p.solved_count, p.accuracy, -p.user_id),
    'confidence': lambda p: (p.avg_confidence or 0, p.accuracy, -p.user_id),
}


def get_solved_count(user):
    if not hasattr(user, 'solved_cache'):
        user.solved_cache = Verdict.objects.filter(
            user=user,
            option__is_correct=True,
        ).count()

    return user.solved_cache


def get_rank(solved_count):
    name = RANKS[0][1]
    for start, rank_name in RANKS:
        if solved_count >= start:
            name = rank_name

    return name


def get_rank_info(solved_count):
    info = {
        'user_rank': get_rank(solved_count),
        'rank_progress': 100,
        'next_rank': '',
        'cases_left': 0,
    }
    for (start, _), (end, next_name) in zip(RANKS, RANKS[1:]):
        if solved_count < end:
            info['rank_progress'] = round(
                (solved_count - start) / (end - start) * 100,
            )
            info['next_rank'] = next_name
            info['cases_left'] = end - solved_count
            break

    return info


def get_players(users_qs):
    annotated = users_qs.annotate(
        total_verdicts=Count('verdicts', distinct=True),
        solved_count=Count(
            'verdicts',
            filter=Q(verdicts__option__is_correct=True),
            distinct=True,
        ),
        avg_confidence=Avg(
            'verdicts__confidences__value',
            filter=Q(verdicts__confidences__option__is_correct=True),
        ),
    ).filter(total_verdicts__gt=0)

    return players_adapter.validate_python(annotated, from_attributes=True)


def build_board(players, current_user, category, limit):
    ordered = sorted(players, key=SORT_KEYS[category], reverse=True)

    rows = []
    for place, player in enumerate(ordered, start=1):
        is_me = (
            current_user.is_authenticated and player.user_id == current_user.id
        )
        if place > limit and not is_me:
            continue

        rows.append(
            {
                'place': place,
                'user_id': player.user_id,
                'username': player.username,
                'solved_count': player.solved_count,
                'total_verdicts': player.total_verdicts,
                'accuracy': round(player.accuracy * 100, 2),
                'confidence': round(player.avg_confidence or 0, 2),
                'is_me': is_me,
            },
        )

    return rows


def get_leaderboards_context(user, limit=10):
    friends_list = []
    scopes = {'global': User.objects.filter(is_active=True)}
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
        scopes['friends'] = User.objects.filter(id__in=[*friend_ids, user.id])

    boards = {'friends': {category: [] for category in SORT_KEYS}}
    for scope, users_qs in scopes.items():
        players = get_players(users_qs)
        boards[scope] = {
            category: build_board(players, user, category, limit)
            for category in SORT_KEYS
        }

    rows = [
        row
        for board in boards.values()
        for category_rows in board.values()
        for row in category_rows
    ]
    looks = get_looks(
        {row['user_id'] for row in rows}
        | {friend.id for friend in friends_list},
    )
    for row in rows:
        row['look'] = looks[row['user_id']]

    for friend in friends_list:
        friend.look = looks[friend.id]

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
