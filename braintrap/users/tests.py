from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from cases.models import Case
from users.models import UserInvite

__all__ = ('NextRedirectTests', 'SignupTests')


def __dir__():
    return __all__


PASSWORD = 'Detective-2026!'


def signup(client, next_url=''):
    data = {
        'username': 'watson',
        'email': 'watson@example.com',
        'password1': PASSWORD,
        'password2': PASSWORD,
        'next': next_url,
    }
    return client.post(reverse('users:signup'), data)


class SignupTests(TestCase):
    def test_password_rules_shown(self):
        response = self.client.get(reverse('users:signup'))
        self.assertContains(response, 'auth-help')

    def test_user_saved_once_and_logged_in(self):
        response = signup(self.client)
        self.assertRedirects(response, reverse('stats:profile'))
        user = get_user_model().objects.get(username='watson')
        self.assertTrue(user.is_active)
        self.assertEqual(UserInvite.objects.filter(user=user).count(), 1)
        self.assertEqual(int(self.client.session['_auth_user_id']), user.id)

    def test_foreign_next_goes_to_profile(self):
        response = signup(self.client, 'https://evil.example.com/')
        self.assertRedirects(response, reverse('stats:profile'))


class NextRedirectTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='holmes',
            password=PASSWORD,
        )
        cls.case = Case.objects.create(title='Дело', statement='Т')
        cls.case_url = reverse('cases:detail', args=[cls.case.pk])

    def login(self, next_url=''):
        data = {'username': 'holmes', 'password': PASSWORD, 'next': next_url}
        return self.client.post(reverse('users:login'), data)

    def test_case_page_passes_next(self):
        response = self.client.get(self.case_url)
        self.assertContains(response, f'?next={self.case_url}')

    def test_plain_login_goes_home(self):
        response = self.login()
        self.assertRedirects(response, reverse('homepage:main'))

    def test_login_from_case_returns_to_case(self):
        response = self.login(self.case_url)
        self.assertRedirects(response, self.case_url)

    def test_signup_from_case_returns_to_case(self):
        response = signup(self.client, self.case_url)
        self.assertRedirects(response, self.case_url)

    def test_login_page_passes_next_to_signup(self):
        url = reverse('users:login') + f'?next={self.case_url}'
        response = self.client.get(url)
        self.assertContains(
            response,
            reverse('users:signup') + f'?next={self.case_url}',
        )

    def test_invite_returns_to_invite_page(self):
        invite = UserInvite.objects.get(user=self.user)
        invite_url = reverse('users:accept_invite', args=[invite.code])
        response = self.client.post(invite_url)
        login_url = reverse('users:login') + f'?next={invite_url}'
        self.assertRedirects(response, login_url)

        get_user_model().objects.create_user(
            username='watson',
            password=PASSWORD,
        )
        data = {'username': 'watson', 'password': PASSWORD, 'next': invite_url}
        response = self.client.post(reverse('users:login'), data)
        self.assertRedirects(response, invite_url)
