__all__ = ('get_leaderboards_context',)

from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Q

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
        avg_confidence=Avg(
            'verdicts__confidences__value',
            filter=Q(verdicts__confidences__option__is_correct=True),
        ),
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


def __dir__():
    return __all__
