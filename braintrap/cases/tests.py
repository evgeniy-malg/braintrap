from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from cases.forms import ConfidenceForm
from cases.models import Case, Option, Verdict
from traps.models import Trap

__all__ = ('ConfidenceTests',)


def __dir__():
    return __all__


class ConfidenceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='detective',
            password='pass12345',
        )
        trap = Trap.objects.create(name='Ловушка', description='Описание')
        cls.case = Case.objects.create(title='Дело', statement='Текст')
        cls.options = [
            Option.objects.create(
                case=cls.case,
                letter=letter,
                text=f'Вариант {letter}',
                is_correct=letter == 'A',
                trap=None if letter == 'A' else trap,
                explanation='Разбор',
            )
            for letter in 'ABCD'
        ]

    def make_data(self, values):
        return {
            f'option_{option.id}': value
            for option, value in zip(self.options, values)
        }

    def test_sum_must_be_100(self):
        form = ConfidenceForm(self.make_data([50, 20, 20, 20]), case=self.case)
        self.assertFalse(form.is_valid())

    def test_one_option_must_lead(self):
        form = ConfidenceForm(self.make_data([40, 40, 10, 10]), case=self.case)
        self.assertFalse(form.is_valid())

    def test_save_picks_biggest_option(self):
        form = ConfidenceForm(self.make_data([20, 50, 20, 10]), case=self.case)
        self.assertTrue(form.is_valid())
        verdict = form.save(self.user, self.case)
        self.assertEqual(verdict.option, self.options[1])
        self.assertEqual(verdict.confidences.count(), 4)

    def test_score(self):
        form = ConfidenceForm(self.make_data([100, 0, 0, 0]), case=self.case)
        form.is_valid()
        self.assertEqual(form.save(self.user, self.case).score, 100)

    def test_post_creates_verdict(self):
        self.client.force_login(self.user)
        url = reverse('cases:detail', args=[self.case.pk])
        self.client.post(url, self.make_data([70, 10, 10, 10]))
        verdict = Verdict.objects.get(user=self.user, case=self.case)
        self.assertEqual(verdict.score, 94)
