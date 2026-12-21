import json

import sympy as sp
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import Client, SimpleTestCase, TestCase
from django.urls import reverse

from accounts.access import ADMIN_GROUP
from accounts.views import assign_student
from .content import TOPICS
from .forms import CalculatorForm, form_data_from_payload
from .services.calculations import (
    calculate, determinant, dot_product, eigen, inverse, matrix_matrix,
    matrix_vector, solve_system, zero_matrix,
)
from .services.exercises import grade
from .services.parsing import MathInputError, parse_matrix, parse_scalar
from .services.presentation import result_context


class ExactInputTests(SimpleTestCase):
    def test_exact_fractions_decimals_roots_and_complex_numbers(self):
        for value, expected in [('0,125', sp.Rational(1, 8)), ('1/3', sp.Rational(1, 3)),
                                ('sqrt(2)^2', sp.Integer(2)), ('1+2i', 1 + 2*sp.I),
                                ('1e-3', sp.Rational(1, 1000)), ('−3/2', -sp.Rational(3, 2)),
                                ('sqrt(1,2)', sp.sqrt(sp.Rational(6, 5)))]:
            with self.subTest(value=value):
                self.assertEqual(parse_scalar(value), expected)

    def test_code_names_and_nonfinite_values_are_rejected(self):
        for value in ['__import__("os")', 'x+1', 'sqrt.__class__', '[1,2]', 'float("inf")',
                      '1/0', 'nan', 'sqrt(1,2,3)', '1e19', '1000001', '2^7', '9'*65, True, None]:
            with self.subTest(value=value), self.assertRaises(MathInputError):
                parse_scalar(value)

    def test_matrix_shape_and_cell_validation(self):
        for value in [[], [[]], [[1], [1, 2]], [[1]]*6, [['1/0']]]:
            with self.subTest(value=value), self.assertRaises(MathInputError):
                parse_matrix(value)
        self.assertEqual(parse_matrix([['1/3', 'i']]), sp.Matrix([[sp.Rational(1, 3), sp.I]]))

    def test_forms_reject_incompatible_dimensions(self):
        payloads = {
            'gauss': {'a': [[1, 2]], 'b': [[1], [2]]},
            'matrice-vecteur': {'a': [[1, 2]], 'v': [[1]]},
            'matrice-matrice': {'a': [[1, 2]], 'b': [[1]]},
            'produit-scalaire': {'u': [[1]], 'v': [[1], [2]]},
            'determinant': {'a': [[1, 2]]},
            'inverse': {'a': [[1, 2]]},
            'valeurs-propres': {'a': [[1, 2]]},
        }
        for topic, payload in payloads.items():
            with self.subTest(topic=topic):
                self.assertFalse(CalculatorForm(topic, form_data_from_payload(topic, payload)).is_valid())

    def test_resize_preserves_cells_and_initializes_new_cells(self):
        form = CalculatorForm('determinant', {'action': 'resize', 'a_rows': '3', 'a_cols': '2',
                                             'a_0_0': '7', 'a_0_1': '2', 'a_1_0': '3', 'a_1_1': '4'})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data['matrices']['a'], sp.Matrix([[7, 2, 0], [3, 4, 0], [0, 0, 0]]))

    def test_dimension_limits_and_vector_shape(self):
        for payload in [{'a': [[1, 2], [3]]}, {'a': [[1]]*6}, {'a': 'bad'}]:
            with self.subTest(payload=payload), self.assertRaises(MathInputError):
                form_data_from_payload('inverse', payload)
        form = CalculatorForm('gauss', form_data_from_payload('gauss', {'a': [[1]], 'b': [[1, 2]]}))
        self.assertFalse(form.is_valid())
        with self.assertRaises(MathInputError):
            form_data_from_payload('valeurs-propres', {'a': sp.eye(4).tolist()})


class LinearCalculationTests(SimpleTestCase):
    def test_gauss_unique_solution_with_row_exchange(self):
        a, b = sp.Matrix([[0, 2], [1, 1]]), sp.Matrix([4, 3])
        result = solve_system(a, b)
        self.assertEqual(result.kind, 'unique')
        self.assertEqual(result.answer, sp.Matrix([1, 2]))
        self.assertTrue(result.meta['verified'])
        self.assertTrue(any('Échanger' in step.title for step in result.steps))

    def test_gauss_inconsistent_system(self):
        result = solve_system(sp.Matrix([[1, 1], [2, 2]]), sp.Matrix([1, 3]))
        self.assertEqual(result.kind, 'impossible')
        self.assertIsNone(result.answer)
        self.assertEqual((result.meta['rank_a'], result.meta['rank_augmented']), (1, 2))

    def test_gauss_free_variables_cover_all_solutions(self):
        a, b = sp.Matrix([[0, 1, 2], [0, 2, 4]]), sp.Matrix([3, 6])
        result = solve_system(a, b)
        self.assertEqual(result.kind, 'infinite')
        self.assertEqual(len(result.meta['parameters']), 2)
        self.assertTrue(zero_matrix(a*result.answer-b))
        self.assertEqual(result.answer.subs(dict.fromkeys(result.meta['parameters'], 0)), sp.Matrix([0, 3, 0]))

    def test_zero_system_has_all_variables_free(self):
        result = solve_system(sp.zeros(2, 3), sp.zeros(2, 1))
        self.assertEqual(len(result.meta['parameters']), 3)
        self.assertEqual(result.kind, 'infinite')

    def test_overdetermined_consistent_system(self):
        result = solve_system(sp.Matrix([[1, 0], [0, 1], [1, 1]]), sp.Matrix([2, 3, 5]))
        self.assertEqual(result.answer, sp.Matrix([2, 3]))
        self.assertTrue(result.meta['verified'])

    def test_matrix_vector_rotation_exact(self):
        a = parse_matrix([['sqrt(2)/2', '-sqrt(2)/2'], ['sqrt(2)/2', 'sqrt(2)/2']])
        result = matrix_vector(a, sp.Matrix([1, 0]))
        self.assertEqual(result.answer, sp.Matrix([sp.sqrt(2)/2, sp.sqrt(2)/2]))

    def test_matrix_products_order_and_rectangular_shapes(self):
        a, b = sp.Matrix([[1, 1], [0, 1]]), sp.diag(2, 3)
        result = matrix_matrix(a, b)
        self.assertFalse(result.meta['commute'])
        self.assertEqual(result.answer, sp.Matrix([[2, 3], [0, 3]]))
        result = matrix_matrix(sp.Matrix([[1, 2, 3]]), sp.Matrix([[1, 0], [0, 1], [1, 1]]))
        self.assertEqual(result.answer, sp.Matrix([[4, 5]]))
        self.assertIsNone(result.meta['commute'])

    def test_dot_product_angle_and_orthogonal_projection(self):
        u, v = sp.Matrix([3, 1]), sp.Matrix([1, 2])
        result = dot_product(u, v)
        self.assertEqual(result.answer, 5)
        self.assertEqual(result.meta['projection'], v)
        self.assertEqual((v.T*(u-result.meta['projection']))[0], 0)
        self.assertEqual(dot_product(sp.Matrix([1, 0]), sp.Matrix([0, 1])).meta['angle'], 90)

    def test_zero_vector_reports_undefined_angle(self):
        result = dot_product(sp.zeros(2, 1), sp.zeros(2, 1))
        self.assertIsNone(result.meta['angle'])
        self.assertIsNone(result.meta['cosine'])
        self.assertIsNone(result.meta['projection'])
        self.assertEqual(result.kind, 'warning')

    def test_complex_inner_product_is_hermitian(self):
        u, v = sp.Matrix([1+sp.I, 2]), sp.Matrix([sp.I, 1])
        result = dot_product(u, v)
        self.assertEqual(result.answer, 3+sp.I)
        self.assertTrue(zero_matrix(v.H*(u-result.meta['projection'])))
        self.assertIsNone(result.meta['angle'])

    def test_determinant_sarrus_and_larger_matrix_with_swaps(self):
        self.assertEqual(determinant(sp.Matrix([[1, 2, 3], [0, 1, 4], [5, 6, 0]])).answer, 1)
        a = sp.Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 2, 0], [0, 0, 0, 3]])
        self.assertEqual(determinant(a).answer, -6)
        self.assertEqual(determinant(sp.Matrix([[7]])).answer, 7)

    def test_inverse_gauss_jordan_and_two_sided_verification(self):
        for a in [sp.Matrix([[2]]), sp.Matrix([[1, 2], [3, 4]]),
                  sp.Matrix([[0, 1, 0], [1, 0, 2], [0, 0, 1]])]:
            with self.subTest(a=a):
                result = inverse(a)
                self.assertEqual(a*result.answer, sp.eye(a.rows))
                self.assertEqual(result.answer*a, sp.eye(a.rows))
                self.assertTrue(result.meta['verified'])

    def test_singular_inverse_has_no_answer(self):
        a = sp.Matrix([[1, 2], [2, 4]])
        self.assertEqual(determinant(a).kind, 'singular')
        result = inverse(a)
        self.assertEqual(result.kind, 'singular')
        self.assertIsNone(result.answer)

    def test_eigenpairs_real_complex_repeated_and_defective(self):
        cases = [(sp.Matrix([[2, 1], [1, 2]]), {1: 1, 3: 1}, True),
                 (sp.Matrix([[0, -1], [1, 0]]), {-sp.I: 1, sp.I: 1}, True),
                 (sp.eye(3)*2, {2: 3}, True),
                 (sp.Matrix([[1, 1], [0, 1]]), {1: 2}, False),
                 (sp.diag(0, 2), {0: 1, 2: 1}, True)]
        for a, expected, diagonalizable in cases:
            with self.subTest(a=a):
                result = eigen(a)
                self.assertTrue(result.meta['exact'])
                self.assertEqual({space['value']: space['multiplicity'] for space in result.meta['spaces']}, expected)
                self.assertEqual(result.meta['diagonalizable'], diagonalizable)
                for space in result.meta['spaces']:
                    for item in space['basis']:
                        self.assertTrue(item['verified'])
                        self.assertNotEqual(item['vector'], sp.zeros(a.rows, 1))
                        self.assertTrue(zero_matrix(a*item['vector']-space['value']*item['vector']))

    def test_cubic_numeric_fallback_has_small_residuals(self):
        result = eigen(sp.Matrix([[0, 1, 0], [0, 0, 1], [1, 1, 0]]))
        self.assertFalse(result.meta['exact'])
        self.assertIsNone(result.meta['diagonalizable'])
        self.assertEqual(len(result.meta['spaces']), 3)
        self.assertTrue(all(space['basis'][0]['verified'] for space in result.meta['spaces']))

    def test_services_reject_undefined_operations(self):
        for operation in [lambda: inverse(sp.ones(2, 3)), lambda: eigen(sp.eye(4)),
                          lambda: matrix_vector(sp.ones(2, 3), sp.ones(2, 1)),
                          lambda: matrix_matrix(sp.ones(2, 3), sp.ones(2, 2)),
                          lambda: dot_product(sp.ones(2, 1), sp.ones(3, 1))]:
            with self.subTest(operation=operation), self.assertRaises(MathInputError):
                operation()

    def test_examples_presets_and_exercise_corrections(self):
        for topic, content in TOPICS.items():
            for label, payload in content['presets']:
                with self.subTest(topic=topic, preset=label):
                    matrices = {key: parse_matrix(value) for key, value in payload.items()}
                    context = result_context(topic, matrices, calculate(topic, matrices), chart=False)
                    self.assertTrue(context['steps'])
                    json.dumps(context)
            for exercise in content['exercises']:
                with self.subTest(topic=topic, exercise=exercise['id']):
                    answer = exercise['expected'][0]
                    if exercise['answer_type'] != 'classification':
                        answer = parse_scalar(answer)
                    self.assertTrue(grade(exercise, answer, topic)['correct'])


class LinearAlgebraPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.student = User.objects.create_user('linear-student', password='Test-Study-2026!')
        assign_student(cls.student)
        cls.restricted = User.objects.create_user('restricted')
        cls.admin = User.objects.create_user('linear-admin')
        cls.admin.groups.add(Group.objects.get(name=ADMIN_GROUP))

    def setUp(self):
        self.client.force_login(self.student)

    def test_new_students_and_existing_administrator_role_have_access(self):
        self.assertTrue(self.student.has_perm('accounts.access_linear_algebra'))
        self.assertTrue(self.admin.has_perm('accounts.access_linear_algebra'))
        self.assertFalse(self.restricted.has_perm('accounts.access_linear_algebra'))

    def test_all_lessons_and_index_render_with_navigation(self):
        self.assertContains(self.client.get(reverse('linear_algebra:index')), '14 exercices corrigés')
        for topic in TOPICS:
            with self.subTest(topic=topic):
                response = self.client.get(reverse('linear_algebra:lesson', args=[topic]))
                self.assertContains(response, 'Calculateur interactif')
                self.assertContains(response, 'Exercices d’application')
                self.assertContains(response, 'aria-current="page"')
                self.assertContains(response, '/static/linear_algebra/lesson.js')
                self.assertEqual(len(response.context['exercises']), 2)

    def test_anonymous_and_restricted_access_to_pages_and_apis(self):
        for client, page_status, api_status in [(Client(), 302, 401), (self.client, 403, 403)]:
            if client is self.client:
                client.force_login(self.restricted)
            self.assertEqual(client.get(reverse('linear_algebra:index')).status_code, page_status)
            for topic in TOPICS:
                with self.subTest(topic=topic, status=api_status):
                    self.assertEqual(client.get(reverse('linear_algebra:lesson', args=[topic])).status_code, page_status)
                    for endpoint in ['calculate', 'exercise']:
                        response = client.post(reverse('linear_algebra:'+endpoint, args=[topic]), {})
                        self.assertEqual(response.status_code, api_status)
                        self.assertFalse(response.json()['success'])

    def test_calculation_api_for_all_topics(self):
        for topic, content in TOPICS.items():
            with self.subTest(topic=topic):
                response = self.client.post(reverse('linear_algebra:calculate', args=[topic]),
                                            content['example'], content_type='application/json')
                self.assertEqual(response.status_code, 200)
                data = response.json()
                self.assertTrue(data['success'])
                self.assertIn('Comprendre les étapes', data['html'])
                self.assertTrue(data['result']['steps'])
                self.assertTrue(data['result']['chart'].startswith('data:image/png;base64,'))

    def test_complex_api_omits_real_geometry(self):
        response = self.client.post(reverse('linear_algebra:calculate', args=['produit-scalaire']),
                                    {'u': [['i'], ['1']], 'v': [['1'], ['i']]}, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.json()['result']['chart'])
        self.assertIn('complexes', response.json()['result']['chart_caption'])

    def test_exact_results_beyond_float_range_remain_available(self):
        tiny = '(1e-18)^6/(1e18)^3'
        response = self.client.post(reverse('linear_algebra:calculate', args=['gauss']),
                                    {'a': [[tiny, '1'], ['0', tiny]], 'b': [['1'], ['1']]},
                                    content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['result']['kind'], 'unique')
        self.assertIsNotNone(response.json()['result']['answer_latex'])
        self.assertIsNone(response.json()['result']['chart'])
        self.assertIn('échelle', response.json()['result']['chart_caption'])

    def test_bad_json_shapes_sizes_and_cells_return_400(self):
        url = reverse('linear_algebra:calculate', args=['determinant'])
        for body in ['{bad', '[]', json.dumps({'a': [[1, 2]]}), json.dumps({'a': [['1/0']]}),
                     json.dumps({'a': [[1], [2, 3]]}), ' '*32_001, '['*1500+'0'+']'*1500]:
            with self.subTest(body=body[:60]):
                response = self.client.post(url, body, content_type='application/json')
                self.assertEqual(response.status_code, 400)
                self.assertFalse(response.json()['success'])

    def test_fallback_calculation_resize_and_preset_without_javascript(self):
        url = reverse('linear_algebra:lesson', args=['gauss'])
        data = form_data_from_payload('gauss', TOPICS['gauss']['example'])
        response = self.client.post(url, {**data, 'action': 'calculate'})
        self.assertContains(response, 'solution unique')
        self.assertEqual(response.context['result']['kind'], 'unique')
        response = self.client.post(url, {'action': 'resize', 'a_rows': 3, 'a_cols': 2, 'b_rows': 3, 'b_cols': 1})
        self.assertEqual(response.context['form'].dimensions['a'], {'rows': 3, 'cols': 2})
        self.assertContains(response, 'name="a_2_1"')
        response = self.client.post(url, {'preset': '2'})
        self.assertEqual(response.context['form']['a_cols'].value(), 3)
        self.assertIsNone(response.context['result'])
        self.assertEqual(self.client.post(url, {'preset': '-1'}).status_code, 400)

    def test_exercises_correct_incorrect_and_invalid_answers(self):
        for topic, content in TOPICS.items():
            exercise = content['exercises'][0]
            url = reverse('linear_algebra:exercise', args=[topic])
            with self.subTest(topic=topic):
                response = self.client.post(url, {'exercise_id': exercise['id'], 'answer': exercise['expected'][0]})
                self.assertTrue(response.json()['correct'])
                response = self.client.post(url, {'exercise_id': exercise['id'], 'answer': '999'})
                self.assertFalse(response.json()['correct'])
                response = self.client.post(url, {'exercise_id': exercise['id'], 'answer': '1/0'})
                self.assertEqual(response.status_code, 400)
        url = reverse('linear_algebra:exercise', args=['gauss'])
        self.assertEqual(self.client.post(url, {'exercise_id': 'unknown', 'answer': '2'}).status_code, 400)
        self.assertEqual(self.client.post(url, {'exercise_id': 'gauss-2', 'answer': 'invalid'}).status_code, 400)

    def test_fallback_exercise_feedback_without_javascript(self):
        url = reverse('linear_algebra:lesson', args=['gauss'])
        response = self.client.post(url, {'action': 'exercise', 'exercise_id': 'gauss-1', 'answer': '2'})
        self.assertContains(response, 'Bonne réponse')
        response = self.client.post(url, {'action': 'exercise', 'exercise_id': 'gauss-2', 'answer': 'impossible'})
        self.assertContains(response, 'Bonne réponse')
        response = self.client.post(url, {'action': 'exercise', 'exercise_id': 'gauss-1', 'answer': '1/0'})
        self.assertContains(response, 'Division par zéro')

    def test_csrf_post_only_and_unknown_topic(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.student)
        for endpoint in ['calculate', 'exercise']:
            url = reverse('linear_algebra:'+endpoint, args=['gauss'])
            self.assertEqual(client.post(url, {}).status_code, 403)
            self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.get('/algebre-lineaire/inconnue/').status_code, 404)
        self.assertEqual(self.client.post('/algebre-lineaire/api/inconnue/calculer/', {}).status_code, 404)

    def test_permission_revocation_takes_effect_in_open_session(self):
        self.student.user_permissions.remove(Permission.objects.get(codename='access_linear_algebra'))
        self.assertEqual(self.client.get(reverse('linear_algebra:index')).status_code, 403)
        self.assertEqual(self.client.post(reverse('linear_algebra:calculate', args=['gauss']), {}).status_code, 403)

    def test_calculations_leave_statistical_dataset_unchanged(self):
        session = self.client.session
        session['dataset'] = [12, 15, 18]
        session.save()
        self.client.post(reverse('linear_algebra:calculate', args=['gauss']),
                         TOPICS['gauss']['example'], content_type='application/json')
        self.assertEqual(self.client.session['dataset'], [12, 15, 18])
