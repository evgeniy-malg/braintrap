__all__ = (
    'FriendLookTests',
    'LeaderboardTests',
    'ProfileStatsTests',
    'RadarTests',
    'SpyRoomTests',
)

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.test import TestCase
from django.urls import reverse
from parameterized import parameterized

from cases.models import Case, Confidence, Option, Verdict
from shop.models import Purchase, ShopItem
from stats.models import StatGuess, StatQuestion
from stats.schemas import PlayerStats
from stats.services import (
    build_board,
    get_leaderboards_context,
    get_rank,
    get_spy_room_context,
)
from traps.models import Trap
from users.models import Friendship


def __dir__():
    return __all__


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

    @parameterized.expand(
        [
            (0, 'Стажёр'),
            (4, 'Стажёр'),
            (5, 'Следователь'),
            (11, 'Следователь'),
            (12, 'Детектив'),
            (19, 'Детектив'),
            (20, 'Инспектор'),
            (26, 'Инспектор'),
            (27, 'Шерлок'),
        ],
    )
    def test_get_rank(self, count, expected):
        self.assertEqual(get_rank(count), expected)


class LeaderboardTests(TestCase):
    def player(self, pk, name, solved, total):
        return PlayerStats(
            id=pk,
            username=name,
            solved_count=solved,
            total_verdicts=total,
            avg_confidence=None,
        )

    def test_exact_accuracy_decides_place(self):
        holmes = self.player(1, 'Холмс', 12, 17)
        watson = self.player(2, 'Ватсон', 5, 7)
        rows = build_board([holmes, watson], AnonymousUser(), 'accuracy', 10)

        names = [row['username'] for row in rows]
        self.assertEqual(names, ['Ватсон', 'Холмс'])
        self.assertEqual(rows[0]['accuracy'], 71.43)
        self.assertEqual(rows[1]['accuracy'], 70.59)

    def test_equal_results_ordered_by_id(self):
        first = self.player(1, 'Первый', 3, 4)
        second = self.player(2, 'Второй', 3, 4)
        rows = build_board([second, first], AnonymousUser(), 'accuracy', 10)

        self.assertEqual([row['place'] for row in rows], [1, 2])
        self.assertEqual(rows[0]['username'], 'Первый')

    def test_me_added_below_top(self):
        players = [self.player(pk, f'p{pk}', pk, 20) for pk in range(1, 5)]
        me = User.objects.create_user(username='p1', password='123')
        players[0] = self.player(me.id, 'p1', 0, 20)
        rows = build_board(players, me, 'solved', 2)

        self.assertEqual(len(rows), 3)
        self.assertTrue(rows[-1]['is_me'])
        self.assertEqual(rows[-1]['place'], 4)

    def test_confidence_board_uses_real_values(self):
        user = User.objects.create_user(username='holmes', password='123')
        case = Case.objects.create(title='Дело', statement='...')
        right = Option.objects.create(
            case=case,
            letter='A',
            text='да',
            is_correct=True,
            explanation='...',
        )
        wrong = Option.objects.create(
            case=case,
            letter='B',
            text='нет',
            explanation='...',
        )
        verdict = Verdict.objects.create(user=user, case=case, option=right)
        Confidence.objects.create(verdict=verdict, option=right, value=70)
        Confidence.objects.create(verdict=verdict, option=wrong, value=30)

        boards = get_leaderboards_context(user)['leaderboards']
        self.assertEqual(boards['global']['confidence'][0]['confidence'], 70)

    def test_one_query_per_scope(self):
        user = User.objects.create_user(username='holmes', password='123')
        with self.assertNumQueries(3):
            get_leaderboards_context(user)


class RadarTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username='holmes', password='123')
        self.client.force_login(user)

    def test_no_radar_with_few_traps(self):
        Trap.objects.create(name='Одна', description='...')
        response = self.client.get(reverse('stats:profile'))
        self.assertNotContains(response, 'radarChart')
        self.assertContains(response, 'Паутина появится')

    def test_radar_with_three_traps(self):
        for name in ('Первая', 'Вторая', 'Третья'):
            Trap.objects.create(name=name, description='...')

        response = self.client.get(reverse('stats:profile'))
        self.assertContains(response, 'radarChart')


class FriendLookTests(TestCase):
    def test_friend_sees_wings(self):
        me = User.objects.create_user(username='holmes', password='123')
        friend = User.objects.create_user(username='watson', password='123')
        Friendship.objects.create(user=me, friend=friend)
        Friendship.objects.create(user=friend, friend=me)
        wings = ShopItem.objects.create(
            kind=ShopItem.Kind.WINGS,
            name='Тестовые крылья',
            price=0,
            css_class='wings-test',
        )
        Purchase.objects.create(user=friend, item=wings, is_equipped=True)

        case = Case.objects.create(title='Дело', statement='...')
        option = Option.objects.create(
            case=case,
            letter='A',
            text='да',
            is_correct=True,
            explanation='...',
        )
        Verdict.objects.create(user=friend, case=case, option=option)

        self.client.force_login(me)
        response = self.client.get(reverse('stats:profile'))
        self.assertContains(response, 'wings-test')

        boards = get_leaderboards_context(me)['leaderboards']
        row = boards['friends']['solved'][0]
        self.assertEqual(row['username'], 'watson')
        self.assertEqual(row['look'][ShopItem.Kind.WINGS], 'wings-test')


class SpyRoomTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='spy',
            password='123',
        )
        self.q1 = StatQuestion.objects.create(
            title='Вопрос 1',
            prompt='Сколько процентов?',
            hint='Подсказка 1',
            actual_percent=50,
            source='Источник 1',
            is_published=True,
            order=1,
        )
        self.q2 = StatQuestion.objects.create(
            title='Вопрос 2',
            prompt='Сколько процентов?',
            hint='Подсказка 2',
            actual_percent=60,
            source='Источник 2',
            is_published=True,
            order=2,
        )
        self.hidden = StatQuestion.objects.create(
            title='Скрытый вопрос',
            prompt='Сколько процентов?',
            hint='Подсказка 3',
            actual_percent=70,
            source='Источник 3',
            is_published=False,
            order=3,
        )

    def add_guess(self, question, guess=50):
        return StatGuess.objects.create(
            user=self.user,
            kind=StatGuess.Kind.LIFE,
            target_id=question.id,
            guess=guess,
            actual=question.actual_percent,
        )

    def test_counter_ignores_unpublished_questions(self):
        self.add_guess(self.q1)
        self.add_guess(self.q2)
        self.add_guess(self.hidden)

        context = get_spy_room_context(self.user)

        self.assertEqual(context['total_questions'], 2)
        self.assertEqual(context['answered_count'], 2)
        self.assertTrue(context['all_answered'])
        self.assertIsNone(context['next_q'])

    def test_next_question_link_avoids_loop(self):
        self.add_guess(self.q1)
        self.client.login(username='spy', password='123')
        url = reverse('stats:room') + f'?q={StatGuess.Kind.LIFE}:{self.q1.id}'

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context['next_q'].key,
            f'{StatGuess.Kind.LIFE}:{self.q2.id}',
        )
        self.assertContains(
            response,
            f'?q={StatGuess.Kind.LIFE}:{self.q2.id}',
        )

    def test_summary_shown_when_all_questions_answered(self):
        self.add_guess(self.q1)
        self.add_guess(self.q2)
        self.client.login(username='spy', password='123')
        url = reverse('stats:room') + f'?q={StatGuess.Kind.LIFE}:{self.q2.id}'

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.context['next_q'])
        self.assertTrue(response.context['all_answered'])
        self.assertContains(response, 'Все вопросы пройдены')
        self.assertNotContains(response, 'Следующий вопрос')

    def test_leaderboard_orders_by_exact_average_error(self):
        lupin = User.objects.create_user(username='Люпен', password='123')
        lestrade = User.objects.create_user(
            username='Лестрейд',
            password='123',
        )
        Friendship.objects.create(user=self.user, friend=lupin)
        Friendship.objects.create(user=self.user, friend=lestrade)

        actuals = [80, 70, 60, 50, 88]
        questions = []
        for idx, actual in enumerate(actuals, start=1):
            questions.append(
                StatQuestion.objects.create(
                    title=f'Вопрос {idx}',
                    prompt='Сколько процентов?',
                    hint='Подсказка',
                    actual_percent=actual,
                    source='Источник',
                    is_published=True,
                    order=10 + idx,
                ),
            )

        lupin_guesses = [60, 60, 52, 45]
        lestrade_guesses = [60, 60, 52, 45, 77]

        for question, guess in zip(questions, lupin_guesses):
            StatGuess.objects.create(
                user=lupin,
                kind=StatGuess.Kind.LIFE,
                target_id=question.id,
                guess=guess,
                actual=question.actual_percent,
            )

        for question, guess in zip(questions, lestrade_guesses):
            StatGuess.objects.create(
                user=lestrade,
                kind=StatGuess.Kind.LIFE,
                target_id=question.id,
                guess=guess,
                actual=question.actual_percent,
            )

        context = get_spy_room_context(self.user)
        board = context['leaderboard']

        self.assertEqual(board[0]['username'], 'Люпен')
        self.assertEqual(board[1]['username'], 'Лестрейд')
        self.assertAlmostEqual(board[0]['avg_error'], 10.75)
        self.assertAlmostEqual(board[1]['avg_error'], 10.8)

    def test_errors_use_saved_actual_from_guess(self):
        StatGuess.objects.create(
            user=self.user,
            kind=StatGuess.Kind.LIFE,
            target_id=self.q1.id,
            guess=80,
            actual=80,
        )
        self.q1.actual_percent = 85
        self.q1.save()

        key = f'{StatGuess.Kind.LIFE}:{self.q1.id}'
        context = get_spy_room_context(self.user, selected_key=key)

        self.assertEqual(context['my_avg_error'], 0)
        self.assertEqual(context['current_q'].actual, 80)
        self.assertEqual(context['leaderboard'][0]['avg_error'], 0)
        self.assertEqual(context['question_results'][0]['diff'], 0)
