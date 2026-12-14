__all__ = ('ProfileStatsTests',)

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from cases.models import Case, Confidence, Option, Verdict
from stats.views import get_rank
from traps.models import Trap

User = get_user_model()


class ProfileStatsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='detective',
            password='123',
        )
        self.other_user = User.objects.create_user(
            username='watson',
            password='123',
        )
        self.trap_survivor = Trap.objects.create(
            name='Ошибка выжившего',
            description='...',
        )
        self.trap_majority = Trap.objects.create(
            name='Апелляция к большинству',
            description='...',
        )

        self.case1 = Case.objects.create(title='Дело 1', statement='...')
        self.c1_ok = Option.objects.create(
            case=self.case1,
            letter='A',
            text='ok',
            is_correct=True,
            explanation='...',
        )
        self.c1_t1 = Option.objects.create(
            case=self.case1,
            letter='B',
            text='t1',
            trap=self.trap_survivor,
            explanation='...',
        )
        self.c1_t2 = Option.objects.create(
            case=self.case1,
            letter='C',
            text='t2',
            trap=self.trap_majority,
            explanation='...',
        )

        self.case2 = Case.objects.create(title='Дело 2', statement='...')
        self.c2_ok = Option.objects.create(
            case=self.case2,
            letter='A',
            text='ok',
            is_correct=True,
            explanation='...',
        )
        self.c2_t1 = Option.objects.create(
            case=self.case2,
            letter='B',
            text='t1',
            trap=self.trap_survivor,
            explanation='...',
        )
        self.c2_t2 = Option.objects.create(
            case=self.case2,
            letter='C',
            text='t2',
            trap=self.trap_majority,
            explanation='...',
        )

    def test_profile_requires_login(self):
        response = self.client.get(reverse('stats:profile'))
        self.assertEqual(response.status_code, 302)

    def test_empty_profile_metrics(self):
        self.client.login(username='detective', password='123')
        response = self.client.get(reverse('stats:profile'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_count'], 0)
        self.assertEqual(response.context['solved_count'], 0)
        self.assertEqual(response.context['accuracy'], 0)
        self.assertEqual(response.context['rank'], 'Стажёр')

        for item in response.context['trap_stats']:
            self.assertEqual(item['resistance'], 0)

    def make_verdict(self, user, case, option, values):
        verdict = Verdict.objects.create(user=user, case=case, option=option)
        for case_option, value in zip(case.options.all(), values):
            Confidence.objects.create(
                verdict=verdict,
                option=case_option,
                value=value,
            )

    def test_profile_metrics_match_real_verdicts(self):
        self.make_verdict(self.user, self.case1, self.c1_ok, [100, 0, 0])
        self.make_verdict(self.user, self.case2, self.c2_t1, [20, 70, 10])
        self.make_verdict(self.other_user, self.case1, self.c1_ok, [0, 0, 100])

        self.client.login(username='detective', password='123')
        response = self.client.get(reverse('stats:profile'))

        self.assertEqual(response.context['solved_count'], 1)
        self.assertEqual(response.context['total_count'], 2)
        self.assertEqual(response.context['accuracy'], 50)

        stats = {
            item['name']: item['resistance']
            for item in response.context['trap_stats']
        }
        self.assertEqual(stats['Ошибка выжившего'], 65)
        self.assertEqual(stats['Апелляция к большинству'], 95)

    def test_get_rank(self):
        self.assertEqual(get_rank(0), 'Стажёр')
        self.assertEqual(get_rank(2), 'Стажёр')
        self.assertEqual(get_rank(3), 'Следователь')
        self.assertEqual(get_rank(6), 'Следователь')
        self.assertEqual(get_rank(7), 'Детектив')
        self.assertEqual(get_rank(14), 'Детектив')
        self.assertEqual(get_rank(15), 'Шерлок')


def __dir__():
    return __all__
