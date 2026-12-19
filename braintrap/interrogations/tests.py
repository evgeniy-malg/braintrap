from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from interrogations.models import (
    Interrogation,
    Step,
    StepAnswer,
    StepAttempt,
    StepOption,
)

__all__ = ('StepAttemptTests', 'UnsolvedFilterTests')


def __dir__():
    return __all__


def make_interrogation(title):
    interrogation = Interrogation.objects.create(
        title=title,
        story='Т',
        conclusion='Т',
    )
    for number in (1, 2):
        step = Step.objects.create(
            interrogation=interrogation,
            number=number,
            question='?',
            hint='Подсказка',
            explanation='?',
        )
        for text in ('Игорь', 'Анна', 'Олег'):
            StepOption.objects.create(
                step=step,
                text=text,
                is_correct=text == 'Анна',
            )

    return interrogation


def answer(user, step, *texts):
    step_answer, _ = StepAnswer.objects.get_or_create(user=user, step=step)
    for text in texts:
        StepAttempt.objects.create(
            answer=step_answer,
            option=step.options.get(text=text),
        )


class UnsolvedFilterTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='watson',
            password='pass12345',
        )
        finished = make_interrogation('Завершённый')
        started = make_interrogation('Начатый')
        for step in finished.steps.all():
            answer(cls.user, step, 'Анна')

        answer(cls.user, started.steps.first(), 'Анна')

    def test_only_finished_marked(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('interrogations:list'))
        self.assertEqual(response.content.decode().count('data-solved'), 1)
        self.assertContains(response, 'data-unsolved-toggle')


class StepAttemptTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='watson',
            password='pass12345',
        )
        cls.interrogation = make_interrogation('Утечка')
        cls.step = cls.interrogation.steps.get(number=1)
        cls.url = reverse('interrogations:detail', args=[cls.interrogation.pk])

    def setUp(self):
        self.client.force_login(self.user)

    def choose(self, text):
        option = self.step.options.get(text=text)
        return self.client.post(self.url, {'option': option.pk})

    def test_wrong_option_stays_crossed_after_relogin(self):
        self.choose('Игорь')
        self.client.logout()
        self.client.force_login(self.user)

        response = self.client.get(self.url)
        igor = self.step.options.get(text='Игорь')
        self.assertEqual(response.context['crossed'], {igor.id})
        self.assertContains(response, 'option-crossed')

    def test_same_option_does_not_spend_attempt(self):
        self.choose('Игорь')
        self.choose('Игорь')
        step_answer = StepAnswer.objects.get(user=self.user, step=self.step)
        self.assertEqual(step_answer.attempts, 1)
        self.assertFalse(step_answer.is_finished)

    def test_second_try_gives_half_points(self):
        self.choose('Игорь')
        self.choose('Анна')
        step_answer = StepAnswer.objects.get(user=self.user, step=self.step)
        self.assertTrue(step_answer.is_solved)
        self.assertEqual(step_answer.points, StepAnswer.FULL_POINTS // 2)

    def test_two_wrong_finish_step(self):
        self.choose('Игорь')
        self.choose('Олег')
        step_answer = StepAnswer.objects.get(user=self.user, step=self.step)
        self.assertTrue(step_answer.is_finished)
        self.assertEqual(step_answer.points, 0)
