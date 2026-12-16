from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from interrogations.models import Interrogation, Step, StepAnswer

__all__ = ('UnsolvedFilterTests',)


def __dir__():
    return __all__


class UnsolvedFilterTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='watson',
            password='pass12345',
        )
        cls.finished = Interrogation.objects.create(
            title='Завершённый',
            story='Т',
            conclusion='Т',
        )
        cls.started = Interrogation.objects.create(
            title='Начатый',
            story='Т',
            conclusion='Т',
        )
        for interrogation in (cls.finished, cls.started):
            for number in (1, 2):
                Step.objects.create(
                    interrogation=interrogation,
                    number=number,
                    question='?',
                    hint='?',
                    explanation='?',
                )

        for step in cls.finished.steps.all():
            StepAnswer.objects.create(
                user=cls.user,
                step=step,
                attempts=1,
                is_solved=True,
            )

        StepAnswer.objects.create(
            user=cls.user,
            step=cls.started.steps.first(),
            attempts=1,
            is_solved=True,
        )

    def test_only_finished_marked(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('interrogations:list'))
        self.assertEqual(response.content.decode().count('data-solved'), 1)
        self.assertContains(response, 'data-unsolved-toggle')
