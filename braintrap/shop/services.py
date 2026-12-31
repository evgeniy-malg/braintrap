__all__ = ('get_balance', 'get_earned_xp', 'get_look', 'get_looks')

from django.db.models import Sum

from cases.models import Confidence, Verdict
from illusions.models import IllusionAnswer
from interrogations.models import StepAnswer, StepAttempt
from shop.models import Purchase, ShopItem


def __dir__():
    return __all__


DEFAULT_LOOK = {
    ShopItem.Kind.FRAME: 'frame-silver',
    ShopItem.Kind.WINGS: '',
    ShopItem.Kind.GLOW: '',
    ShopItem.Kind.TITLE: '',
}


def get_earned_xp(user):
    confidences = Verdict.confidences.rel.name
    verdicts = Verdict.objects.filter(user=user).prefetch_related(
        f'{confidences}__{Confidence.option.field.name}',
    )
    cases_xp = sum(verdict.score for verdict in verdicts) // 10

    tries = StepAnswer.tries.rel.name
    answers = StepAnswer.objects.filter(user=user).prefetch_related(
        f'{tries}__{StepAttempt.option.field.name}',
    )
    interrogations_xp = sum(answer.points for answer in answers)

    illusions_xp = IllusionAnswer.objects.filter(user=user).aggregate(
        total=Sum(IllusionAnswer.xp.field.name),
    )['total']

    return cases_xp + interrogations_xp + (illusions_xp or 0)


def get_balance(user):
    spent = Purchase.objects.filter(user=user).aggregate(
        total=Sum(Purchase.price.field.name),
    )['total']
    return get_earned_xp(user) - (spent or 0)


def get_looks(user_ids):
    looks = {user_id: dict(DEFAULT_LOOK) for user_id in user_ids}
    equipped = Purchase.objects.filter(
        user_id__in=user_ids,
        is_equipped=True,
    ).select_related(Purchase.item.field.name)

    for purchase in equipped:
        item = purchase.item
        if item.kind == ShopItem.Kind.TITLE:
            looks[purchase.user_id][item.kind] = item.name
        else:
            looks[purchase.user_id][item.kind] = item.css_class

    return looks


def get_look(user):
    return get_looks([user.id])[user.id]
