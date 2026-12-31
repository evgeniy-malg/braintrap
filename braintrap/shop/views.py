from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import TextChoices
from django.shortcuts import redirect, render

from shop.models import Purchase, ShopItem
from shop.services import get_balance, get_look

__all__ = ('Action', 'shop')


def __dir__():
    return __all__


class Action(TextChoices):
    BUY = 'buy', 'купить'
    EQUIP = 'equip', 'надеть'
    UNEQUIP = 'unequip', 'снять'


SECTIONS = (
    (ShopItem.Kind.FRAME, 'Рамки', 'Обрамление твоего аватара.'),
    (ShopItem.Kind.WINGS, 'Крылья', 'Раскрываются по бокам от аватара.'),
    (ShopItem.Kind.GLOW, 'Свечение', 'Сияние вокруг аватара и крыльев.'),
    (ShopItem.Kind.TITLE, 'Титулы', 'Подпись под твоим ником.'),
)


def item_value(item):
    if item.kind == ShopItem.Kind.TITLE:
        return item.name

    return item.css_class


def buy(user, item):
    with transaction.atomic():
        get_user_model().objects.select_for_update().get(pk=user.pk)
        if get_balance(user) < item.price:
            return None

        return Purchase.objects.create(user=user, item=item, price=item.price)


def equip(user, item, purchase):
    if purchase is None and item.price == 0:
        purchase, _ = Purchase.objects.get_or_create(user=user, item=item)

    if purchase:
        Purchase.objects.filter(
            user=user,
            item__kind=item.kind,
        ).update(is_equipped=False)
        purchase.is_equipped = True
        purchase.save()


def buy_and_equip(request, item):
    try:
        purchase = buy(request.user, item)
    except IntegrityError:
        return

    if purchase is None:
        messages.error(request, 'Не хватает XP.')
        return

    messages.success(request, f'«{item.name}» теперь твоё!')
    equip(request.user, item, purchase)


def handle_action(request):
    item_id = request.POST.get('item', '')
    if not item_id.isdigit():
        return

    item = ShopItem.objects.filter(pk=item_id).first()
    if item is None:
        return

    purchase = Purchase.objects.filter(user=request.user, item=item).first()

    match request.POST.get('action'):
        case Action.BUY if purchase is None:
            buy_and_equip(request, item)
        case Action.EQUIP:
            equip(request.user, item, purchase)
        case Action.UNEQUIP if purchase:
            purchase.is_equipped = False
            purchase.save()


@login_required
def shop(request):
    if request.method == 'POST':
        handle_action(request)
        return redirect('shop:index')

    look = get_look(request.user)
    owned_ids = set(
        Purchase.objects.filter(user=request.user).values_list(
            Purchase.item.field.attname,
            flat=True,
        ),
    )
    items = list(ShopItem.objects.all())

    sections = []
    for kind, title, text in SECTIONS:
        cards = []
        for item in items:
            if item.kind != kind:
                continue

            preview = dict(look)
            preview[kind] = item_value(item)
            cards.append(
                {
                    'item': item,
                    'owned': item.id in owned_ids or item.price == 0,
                    'equipped': look[kind] == item_value(item),
                    'preview': preview,
                },
            )

        sections.append(
            {'kind': kind, 'title': title, 'text': text, 'cards': cards},
        )

    context = {
        'actions': Action,
        'sections': sections,
        'balance': get_balance(request.user),
    }
    return render(request, 'shop/index.html', context)
