import io
import shutil
import tempfile
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import override_settings, TestCase
from django.urls import reverse
from PIL import Image

from illusions.models import Illusion, IllusionAnswer, IllusionOption
from shop.services import get_earned_xp

__all__ = ('IllusionTests',)


def __dir__():
    return __all__


MEDIA_ROOT = tempfile.mkdtemp()


def make_image():
    buffer = io.BytesIO()
    Image.new('RGB', (40, 30), 'white').save(buffer, 'PNG')
    return SimpleUploadedFile('test.png', buffer.getvalue())


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class IllusionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='watson',
            password='pass12345',
        )
        cls.illusion = Illusion.objects.create(
            title='Отрезки',
            image=make_image(),
            question='Какой длиннее?',
            explanation='Они равны',
            xp=10,
        )
        cls.right = IllusionOption.objects.create(
            illusion=cls.illusion,
            letter='A',
            text='Равны',
            is_correct=True,
        )
        cls.wrong = IllusionOption.objects.create(
            illusion=cls.illusion,
            letter='B',
            text='Верхний',
        )
        cls.url = reverse('illusions:detail', args=[cls.illusion.pk])

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def test_list(self):
        response = self.client.get(reverse('illusions:list'))
        self.assertContains(response, 'Отрезки')

    def test_hidden_illusion_returns_404(self):
        Illusion.objects.filter(pk=self.illusion.pk).update(
            is_published=False,
        )
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_guest_sees_login_hint(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Войди в аккаунт')

    def test_answer_is_saved_once(self):
        self.client.force_login(self.user)
        response = self.client.post(self.url, {'option': self.wrong.pk})
        self.assertRedirects(response, self.url + '#result')

        self.client.post(self.url, {'option': self.right.pk})
        answer = IllusionAnswer.objects.get(user=self.user)
        self.assertEqual(answer.option, self.wrong)

    def test_empty_answer_shows_error(self):
        self.client.force_login(self.user)
        response = self.client.post(self.url, {})
        self.assertContains(response, 'Выбери один вариант.')

    def test_correct_answer_gives_xp(self):
        self.client.force_login(self.user)
        self.client.post(self.url, {'option': self.right.pk})
        self.assertEqual(get_earned_xp(self.user), 10)

    def test_admin_edit_does_not_change_earned_xp(self):
        self.client.force_login(self.user)
        self.client.post(self.url, {'option': self.right.pk})

        IllusionOption.objects.filter(pk=self.right.pk).update(
            is_correct=False,
        )
        IllusionOption.objects.filter(pk=self.wrong.pk).update(
            is_correct=True,
        )
        Illusion.objects.filter(pk=self.illusion.pk).update(xp=50)

        self.assertEqual(get_earned_xp(self.user), 10)

    def test_answers_are_read_only_in_admin(self):
        admin_user = get_user_model().objects.create_superuser(
            username='admin',
            password='pass12345',
        )
        answer = IllusionAnswer.objects.create(
            user=self.user,
            illusion=self.illusion,
            option=self.wrong,
        )
        self.client.force_login(admin_user)
        url = reverse(
            'admin:illusions_illusionanswer_change',
            args=[answer.pk],
        )
        response = self.client.post(url, {'option': self.right.pk})

        answer.refresh_from_db()
        self.assertEqual(response.status_code, 403)
        self.assertEqual(answer.option, self.wrong)

    def test_result_shows_saved_xp(self):
        self.client.force_login(self.user)
        self.client.post(self.url, {'option': self.right.pk})
        Illusion.objects.filter(pk=self.illusion.pk).update(xp=50)

        response = self.client.get(self.url)
        self.assertContains(response, 'Начислено: +10 XP')
        self.assertNotContains(response, '+50 XP')

    def test_correct_option_locked_after_answer(self):
        third = IllusionOption.objects.create(
            illusion=self.illusion,
            letter='C',
            text='Нижний',
        )
        IllusionAnswer.objects.create(
            user=self.user,
            illusion=self.illusion,
            option=self.right,
            is_correct=True,
            xp=10,
        )
        admin_user = get_user_model().objects.create_superuser(
            username='admin',
            password='pass12345',
        )
        self.client.force_login(admin_user)
        data = {
            'title': self.illusion.title,
            'question': self.illusion.question,
            'explanation': self.illusion.explanation,
            'xp': 10,
            'is_published': 'on',
            'options-TOTAL_FORMS': 3,
            'options-INITIAL_FORMS': 3,
            'options-MIN_NUM_FORMS': 0,
            'options-MAX_NUM_FORMS': 3,
        }
        options = (
            (self.right, False),
            (self.wrong, True),
            (third, False),
        )
        for number, (option, is_correct) in enumerate(options):
            prefix = f'options-{number}-'
            data[prefix + 'id'] = option.pk
            data[prefix + 'illusion'] = self.illusion.pk
            data[prefix + 'letter'] = option.letter
            data[prefix + 'text'] = option.text
            if is_correct:
                data[prefix + 'is_correct'] = 'on'

        url = reverse(
            'admin:illusions_illusion_change',
            args=[self.illusion.pk],
        )
        response = self.client.post(url, data)

        self.right.refresh_from_db()
        self.assertContains(response, 'уже отвечали игроки')
        self.assertTrue(self.right.is_correct)

    def test_answers_cannot_be_deleted_in_admin(self):
        admin_user = get_user_model().objects.create_superuser(
            username='admin',
            password='pass12345',
        )
        answer = IllusionAnswer.objects.create(
            user=self.user,
            illusion=self.illusion,
            option=self.wrong,
        )
        self.client.force_login(admin_user)
        url = reverse(
            'admin:illusions_illusionanswer_delete',
            args=[answer.pk],
        )
        response = self.client.post(url, {'post': 'yes'})

        self.assertEqual(response.status_code, 403)
        self.assertTrue(IllusionAnswer.objects.filter(pk=answer.pk).exists())

    def test_parallel_answer_does_not_fail(self):
        self.client.force_login(self.user)
        with mock.patch(
            'illusions.views.IllusionAnswer.save',
            side_effect=IntegrityError,
        ):
            response = self.client.post(self.url, {'option': self.right.pk})

        self.assertRedirects(response, self.url + '#result')
