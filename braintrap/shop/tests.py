from unittest import mock

from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from shop.models import Purchase, ShopItem
from shop.views import Action

__all__ = ('ShopTests',)


def __dir__():
    return __all__


@mock.patch('shop.views.get_balance', return_value=100)
class ShopTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='watson',
            password='pass12345',
        )
        cls.item = ShopItem.objects.create(
            kind=ShopItem.Kind.TITLE,
            name='Тестовый титул',
            price=50,
        )
        cls.url = reverse('shop:index')

    def setUp(self):
        self.client.force_login(self.user)

    def send(self, action):
        return self.client.post(
            self.url,
            {'item': self.item.pk, 'action': action},
        )

    def buy(self):
        return self.send(Action.BUY)

    def test_buy_creates_purchase_with_price(self, balance):
        self.assertRedirects(self.buy(), self.url)
        purchase = Purchase.objects.get(user=self.user, item=self.item)
        self.assertEqual(purchase.price, 50)
        self.assertTrue(purchase.is_equipped)

    def test_second_buy_does_not_duplicate(self, balance):
        self.buy()
        self.buy()
        self.assertEqual(Purchase.objects.filter(user=self.user).count(), 1)

    def test_not_enough_xp(self, balance):
        balance.return_value = 10
        self.buy()
        self.assertFalse(Purchase.objects.filter(user=self.user).exists())

    def test_equip_and_unequip(self, balance):
        self.buy()
        purchase = Purchase.objects.get(user=self.user, item=self.item)
        for action, expected in (
            (Action.UNEQUIP, False),
            (Action.EQUIP, True),
            ('unknown', True),
        ):
            self.send(action)
            purchase.refresh_from_db()
            self.assertEqual(purchase.is_equipped, expected)

    def test_buttons_use_actions(self, balance):
        response = self.client.get(self.url)
        self.assertContains(response, 'value="buy"')
        self.buy()
        response = self.client.get(self.url)
        self.assertContains(response, 'value="unequip"')

    def test_parallel_buy_does_not_fail(self, balance):
        with mock.patch(
            'shop.views.Purchase.objects.create',
            side_effect=IntegrityError,
        ):
            response = self.buy()

        self.assertRedirects(response, self.url)
