import datetime
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import connection, DatabaseError
from django.forms import inlineformset_factory
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from cases.admin import ConfidenceFormSet
from cases.forms import ConfidenceForm
from cases.models import Case, Category, Confidence, Option, Verdict
from cases.views import CaseDetailView
from traps.models import Trap

__all__ = (
    'AdminKeyTests',
    'CaseOfDayTimezoneTests',
    'ConfidenceTests',
    'PublishedTests',
    'UnsolvedFilterTests',
    'VerdictOptionValidationTests',
)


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

    def test_failed_save_can_be_repeated(self):
        self.client.force_login(self.user)
        url = reverse('cases:detail', args=[self.case.pk])
        data = self.make_data([70, 10, 10, 10])

        with mock.patch.object(
            Confidence.objects,
            'bulk_create',
            side_effect=DatabaseError,
        ):
            with self.assertRaises(DatabaseError):
                self.client.post(url, data)

        self.assertFalse(Verdict.objects.exists())

        self.client.post(url, data)
        verdict = Verdict.objects.get(user=self.user, case=self.case)
        self.assertEqual(verdict.confidences.count(), 4)

    def test_double_submit_returns_to_case(self):
        self.client.force_login(self.user)
        url = reverse('cases:detail', args=[self.case.pk])
        data = self.make_data([70, 10, 10, 10])
        self.client.post(url, data)

        original = CaseDetailView.get_verdict
        calls = []

        def late_check(view):
            calls.append(view)
            if len(calls) == 1:
                return None

            return original(view)

        with mock.patch.object(CaseDetailView, 'get_verdict', late_check):
            response = self.client.post(url, data)

        self.assertRedirects(response, url + '#result')
        self.assertEqual(Verdict.objects.count(), 1)

    def test_score_without_confidences(self):
        verdict = Verdict.objects.create(
            user=self.user,
            case=self.case,
            option=self.options[0],
        )
        self.assertEqual(verdict.score, 0)


class AdminKeyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.admin = user_model.objects.create_superuser(
            username='boss',
            password='pass12345',
        )
        cls.player = user_model.objects.create_user(
            username='detective',
            password='pass12345',
        )
        trap = Trap.objects.create(name='Ловушка', description='Описание')
        category = Category.objects.create(name='Категория')
        cls.case = Case.objects.create(
            title='Дело',
            statement='Текст',
            category=category,
        )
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
        cls.trap = trap

    def make_admin_data(self, correct_letter, first_text='Вариант A'):
        data = {
            'title': self.case.title,
            'statement': self.case.statement,
            'category': self.case.category_id,
            'is_published': 'on',
            'options-TOTAL_FORMS': '4',
            'options-INITIAL_FORMS': '4',
            'options-MIN_NUM_FORMS': '0',
            'options-MAX_NUM_FORMS': '4',
        }
        for index, option in enumerate(self.options):
            prefix = f'options-{index}-'
            is_correct = option.letter == correct_letter
            data[prefix + 'id'] = option.id
            data[prefix + 'case'] = self.case.id
            data[prefix + 'letter'] = option.letter
            data[prefix + 'text'] = first_text if index == 0 else option.text
            data[prefix + 'trap'] = '' if is_correct else self.trap.id
            data[prefix + 'explanation'] = option.explanation
            if is_correct:
                data[prefix + 'is_correct'] = 'on'

        return data

    def answer_case(self, player=None):
        values = {f'option_{option.id}': 0 for option in self.options}
        values[f'option_{self.options[0].id}'] = 100
        form = ConfidenceForm(values, case=self.case)
        form.is_valid()
        form.save(player or self.player, self.case)

    def count_verdict_list_queries(self):
        url = reverse('admin:cases_verdict_changelist')
        with CaptureQueriesContext(connection) as queries:
            self.client.get(url)

        return len(queries)

    def test_verdict_list_queries_do_not_grow(self):
        self.client.force_login(self.admin)
        self.answer_case()
        one_verdict = self.count_verdict_list_queries()

        for number in range(5):
            player = get_user_model().objects.create_user(
                username=f'player{number}',
                password='pass12345',
            )
            self.answer_case(player)

        self.assertEqual(self.count_verdict_list_queries(), one_verdict)

    def test_key_change_blocked_after_answers(self):
        self.answer_case()
        self.client.force_login(self.admin)
        url = reverse('admin:cases_case_change', args=[self.case.pk])

        response = self.client.post(url, self.make_admin_data('B'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'уже отвечали игроки')
        self.options[0].refresh_from_db()
        self.assertTrue(self.options[0].is_correct)
        self.assertEqual(Verdict.objects.get().score, 100)

    def test_text_fix_allowed_after_answers(self):
        self.answer_case()
        self.client.force_login(self.admin)
        url = reverse('admin:cases_case_change', args=[self.case.pk])

        response = self.client.post(
            url,
            self.make_admin_data('A', first_text='Исправленный текст'),
        )

        self.assertEqual(response.status_code, 302)
        self.options[0].refresh_from_db()
        self.assertEqual(self.options[0].text, 'Исправленный текст')

    def test_key_change_allowed_without_answers(self):
        self.client.force_login(self.admin)
        url = reverse('admin:cases_case_change', args=[self.case.pk])

        response = self.client.post(url, self.make_admin_data('B'))

        self.assertEqual(response.status_code, 302)
        self.options[1].refresh_from_db()
        self.assertTrue(self.options[1].is_correct)


class PublishedTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.visible = Case.objects.create(title='Открытое дело', statement='Т')
        cls.hidden = Case.objects.create(
            title='Скрытое дело',
            statement='Т',
            is_published=False,
        )

    def test_published_queryset(self):
        self.assertEqual(list(Case.objects.published()), [self.visible])

    def test_hidden_case_not_in_catalog(self):
        response = self.client.get(reverse('cases:list'))
        self.assertContains(response, 'Открытое дело')
        self.assertNotContains(response, 'Скрытое дело')

    def test_hidden_case_returns_404(self):
        url = reverse('cases:detail', args=[self.hidden.pk])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_hidden_case_never_case_of_day(self):
        for days in range(3):
            day = timezone.localdate() + datetime.timedelta(days=days)
            with mock.patch(
                'homepage.views.timezone.localdate',
                return_value=day,
            ):
                response = self.client.get(reverse('homepage:main'))

            self.assertEqual(response.context['case_of_day'], self.visible)


class CaseOfDayTimezoneTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.cases = [
            Case.objects.create(title=f'Дело {number}', statement='Т')
            for number in range(2)
        ]

    def get_case_of_day(self):
        moment = datetime.datetime(
            2026,
            12,
            13,
            20,
            30,
            tzinfo=datetime.timezone.utc,
        )
        with mock.patch('django.utils.timezone.now', return_value=moment):
            response = self.client.get(reverse('homepage:main'))

        return response.context['case_of_day']

    def expected(self, day):
        return self.cases[datetime.date(2026, 12, day).toordinal() % 2]

    def test_moscow_by_default(self):
        self.assertEqual(self.get_case_of_day(), self.expected(13))

    def test_player_timezone(self):
        session = self.client.session
        session['detected_tz'] = 'Asia/Yekaterinburg'
        session.save()
        self.assertEqual(self.get_case_of_day(), self.expected(14))


class VerdictOptionValidationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='holmes',
            password='pass12345',
        )
        trap = Trap.objects.create(name='Ловушка', description='Описание')
        cls.case1 = Case.objects.create(title='Дело 1', statement='Текст 1')
        cls.case2 = Case.objects.create(title='Дело 2', statement='Текст 2')

        cls.c1_options = [
            Option.objects.create(
                case=cls.case1,
                letter=letter,
                text=f'Дело 1 — {letter}',
                is_correct=letter == 'A',
                trap=None if letter == 'A' else trap,
                explanation='Разбор',
            )
            for letter in 'ABCD'
        ]
        cls.c2_options = [
            Option.objects.create(
                case=cls.case2,
                letter=letter,
                text=f'Дело 2 — {letter}',
                is_correct=letter == 'A',
                trap=None if letter == 'A' else trap,
                explanation='Разбор',
            )
            for letter in 'ABCD'
        ]

    def test_verdict_rejects_option_from_another_case(self):
        verdict = Verdict(
            user=self.user,
            case=self.case2,
            option=self.c1_options[0],
        )
        with self.assertRaises(ValidationError):
            verdict.full_clean()

    def test_confidence_formset_rejects_swapped_option_from_another_case(self):
        verdict = Verdict.objects.create(
            user=self.user,
            case=self.case1,
            option=self.c1_options[0],
        )
        formset_cls = inlineformset_factory(
            Verdict,
            Confidence,
            formset=ConfidenceFormSet,
            fields=('option', 'value'),
            extra=4,
        )
        swapped_options = [
            self.c1_options[0],
            self.c1_options[1],
            self.c1_options[2],
            self.c2_options[3],
        ]
        values = [70, 10, 10, 10]
        data = {
            'confidences-TOTAL_FORMS': '4',
            'confidences-INITIAL_FORMS': '0',
            'confidences-MIN_NUM_FORMS': '0',
            'confidences-MAX_NUM_FORMS': '4',
        }
        for idx, (opt, val) in enumerate(zip(swapped_options, values)):
            data[f'confidences-{idx}-option'] = opt.id
            data[f'confidences-{idx}-value'] = val

        formset = formset_cls(data, instance=verdict, prefix='confidences')
        self.assertFalse(formset.is_valid())


class UnsolvedFilterTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='watson',
            password='pass12345',
        )
        cls.category = Category.objects.create(name='Город')
        cls.solved = Case.objects.create(
            title='Раскрытое',
            statement='Т',
            category=cls.category,
        )
        cls.open = Case.objects.create(
            title='Нераскрытое',
            statement='Т',
            category=cls.category,
        )
        cls.other = Case.objects.create(title='Другое', statement='Т')
        option = Option.objects.create(
            case=cls.solved,
            letter='A',
            text='да',
            is_correct=True,
        )
        Verdict.objects.create(user=cls.user, case=cls.solved, option=option)

    def test_answered_case_marked(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('cases:list'))
        self.assertEqual(response.content.decode().count('data-solved'), 1)
        self.assertContains(response, 'data-unsolved-toggle')

    def test_guest_has_no_toggle(self):
        response = self.client.get(reverse('cases:list'))
        self.assertNotContains(response, 'data-unsolved-toggle')
