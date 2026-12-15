__all__ = ('get_balance', 'get_earned_xp', 'get_look')

from django.db.models import Sum

from cases.models import Verdict
from illusions.models import IllusionAnswer
from interrogations.models import StepAnswer
from shop.models import Purchase, ShopItem

DEFAULT_LOOK = {
    ShopItem.Kind.FRAME: 'frame-silver',
    ShopItem.Kind.WINGS: '',
    ShopItem.Kind.GLOW: '',
    ShopItem.Kind.TITLE: '',
}


def __dir__():
    return __all__


def get_earned_xp(user):
    verdicts = Verdict.objects.filter(user=user).prefetch_related(
        'confidences__option',
    )
    cases_xp = sum(verdict.score for verdict in verdicts) // 10

    answers = StepAnswer.objects.filter(user=user)
    interrogations_xp = sum(answer.points for answer in answers)

    illusions_xp = IllusionAnswer.objects.filter(
        user=user,
        option__is_correct=True,
    ).aggregate(total=Sum('illusion__xp'))['total']

    return cases_xp + interrogations_xp + (illusions_xp or 0)


def get_balance(user):
    spent = Purchase.objects.filter(user=user).aggregate(
        total=Sum('price'),
    )['total']
    return get_earned_xp(user) - (spent or 0)


def get_look(user):
    look = dict(DEFAULT_LOOK)
    equipped = Purchase.objects.filter(
        user=user,
        is_equipped=True,
    ).select_related('item')

    for purchase in equipped:
        item = purchase.item
        if item.kind == ShopItem.Kind.TITLE:
            look[item.kind] = item.name
        else:
            look[item.kind] = item.css_class

    return look
