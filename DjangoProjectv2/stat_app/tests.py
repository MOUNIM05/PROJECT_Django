import io
import re
from unittest.mock import patch

import openpyxl
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase

from .services import data_service, distribution_service, probability_service, stats_service


class DataServiceTests(SimpleTestCase):
    def test_manual_input_accepts_french_decimals_and_mixed_separators(self):
        cases = {
            '12,5 14,2': [12.5, 14.2],
            '12,5;14,2\n18,75': [12.5, 14.2, 18.75],
            '1 2;3 4\n5\t6': [1, 2, 3, 4, 5, 6],
            '12,15,18,20': [12, 15, 18, 20],
            '12, 15, 18': [12, 15, 18],
            '12.5,14.2': [12.5, 14.2],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(data_service.parse_manual_input(text), (expected, []))

    def test_manual_input_rejects_nonfinite_numbers(self):
        values, invalid = data_service.parse_manual_input('1;nan;inf;abc;2')
        self.assertEqual(values, [1, 2])
        self.assertEqual(invalid, ['nan', 'inf', 'abc'])

    def test_french_csv_detects_and_extracts_decimal_column(self):
        file = SimpleUploadedFile('notes.csv', b'nom;note\nAli;12,5\nSara;14,5\n')
        preview = data_service.inspect_uploaded_file(file)
        self.assertTrue(preview['success'])
        self.assertEqual(preview['numeric_columns'], ['note'])
        self.assertEqual(data_service.extract_column_data_from_file(file, 'note'), ([12.5, 14.5], None))

    def test_single_column_csv_keeps_its_header(self):
        file = SimpleUploadedFile('notes.csv', b'valeur\n12\n15\n18\n')
        preview = data_service.inspect_uploaded_file(file)
        self.assertEqual(preview['columns'], ['valeur'])
        self.assertEqual(data_service.extract_column_data_from_file(file, 'valeur'), ([12, 15, 18], None))

    def test_nonfinite_import_values_are_excluded(self):
        file = SimpleUploadedFile('notes.csv', b'note\n12\ninf\n- inf\nNaN\n15\n')
        self.assertEqual(data_service.extract_column_data_from_file(file, 'note'), ([12, 15], None))


class CalculationTests(SimpleTestCase):
    def test_course_statistics(self):
        central = stats_service.calculate_central_tendencies(data_service.DEFAULT_DATASET)
        variability = stats_service.calculate_variability(data_service.DEFAULT_DATASET)
        self.assertAlmostEqual(central['mean']['value'], 135 / 7, places=4)
        self.assertEqual(central['median']['value'], 18)
        self.assertEqual(central['mode']['value'], [15])
        self.assertAlmostEqual(variability['variance']['val_sample'], 39.9047619, places=4)
        self.assertEqual(variability['range']['value'], 18)

    def test_constant_series_has_no_asymmetry(self):
        self.assertIn('approximativement symétrique', stats_service.calculate_central_tendencies([5, 5, 5])['symmetry'])

    def test_single_observation_has_undefined_sample_variance(self):
        result = stats_service.calculate_variability([5])
        self.assertIsNone(result['variance']['val_sample'])
        self.assertIsNone(result['std_dev']['val_sample'])
        self.assertEqual(result['variance']['val_pop'], 0)
        self.assertNotIn('\\frac{0}{0}', result['variance']['formula_sample_applied'])

    def test_coefficient_of_variation_is_undefined_for_zero_mean(self):
        self.assertIn('N/A', stats_service.calculate_variability([-1, 1])['quartiles']['cv_percent'])

    def test_binomial_outside_support_has_zero_probability(self):
        for k in (-1, 11):
            with self.subTest(k=k):
                self.assertEqual(distribution_service.calculate_binomial(10, 0.5, k)['query']['prob_exact'], 0)

    def test_poisson_handles_large_and_negative_queries(self):
        for rate, k in ((4, -1), (50, 1000)):
            with self.subTest(k=k):
                self.assertEqual(distribution_service.calculate_poisson(rate, k)['query']['prob_exact'], 0)

    def test_urn_and_bayes_reference_results(self):
        urn = probability_service.calculate_discrete_urn({'Rouge': 5, 'Bleue': 3})
        self.assertEqual(urn['prob_list'][0]['prob'], 0.625)
        self.assertEqual(urn['two_draws']['without_replacement']['percent'], '35.71 %')
        posterior = probability_service.calculate_conditional_probabilities()['p_b_given_a']
        self.assertAlmostEqual(posterior, 0.1610, places=4)

    def test_bayes_is_undefined_when_condition_is_impossible(self):
        result = probability_service.calculate_conditional_probabilities(0.01, 0, 0)
        self.assertIsNone(result['p_b_given_a'])
        self.assertEqual(result['p_b_given_a_percent'], 'Non définie')
        self.assertIn('non définie', result['bayes']['calculation_latex'])


class ModuleRegressionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_superuser('verification', 'verification@example.com', None)

    def setUp(self):
        self.client.force_login(self.user)

    def test_probability_number_fields_use_html_decimal_format(self):
        for url in ['/probabilite-conditionnelle/', '/lois-de-probabilite/?law=binomial']:
            with self.subTest(url=url):
                html = self.client.get(url).content.decode()
                values = re.findall(r'<input\b(?=[^>]*type="number")[^>]*value="([^"]*)"', html)
                self.assertTrue(values)
                self.assertTrue(all(',' not in value for value in values), values)

    def test_all_probability_laws_render_with_a_chart(self):
        for law in ('bernoulli', 'binomial', 'uniform_discrete', 'poisson',
                    'uniform_continuous', 'exponential', 'normal', 'standard_normal'):
            with self.subTest(law=law):
                response = self.client.get('/lois-de-probabilite/', {'law': law})
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context['chart_law'].startswith('data:image/png;base64,'))

    def test_manual_editor_preserves_values_when_resubmitted(self):
        session = self.client.session
        session['dataset'] = [12.56789, 14.12345]
        session.save()
        html = self.client.get('/').content.decode()
        text = re.search(r'<textarea\b[^>]*id="pageManualText"[^>]*>(.*?)</textarea>', html, re.S).group(1)
        self.client.post('/api/data/manual/', {'data_text': text})
        self.assertEqual(self.client.session['dataset'], [12.56789, 14.12345])

    def test_invalid_edits_do_not_remove_observations(self):
        session = self.client.session
        session['dataset'] = [1, 2, 3]
        session.save()
        for action, params in [('edit', {'index': 0, 'value': 'nan'}),
                               ('add', {'value': 'inf'}), ('delete', {'index': 50})]:
            with self.subTest(action=action):
                response = self.client.post('/api/data/' + action + '/', params)
                self.assertFalse(response.json()['success'])
                self.assertEqual(self.client.session['dataset'], [1, 2, 3])

    def test_invalid_query_parameters_do_not_crash_modules(self):
        queries = [
            ('/probabilite-discrete/', {'rouge': 'abc', 'bleue': ''}),
            ('/lois-de-probabilite/', {'law': 'normal', 'sigma': 'nan', 'mu': ''}),
            ('/lois-de-probabilite/', {'law': 'binomial', 'n': 'abc', 'p': ''}),
            ('/lois-de-probabilite/', {'law': 'poisson', 'lambda': 'inf', 'k': 'abc'}),
        ]
        for url, query in queries:
            with self.subTest(query=query):
                self.assertEqual(self.client.get(url, query).status_code, 200)

    def test_charts_receive_the_same_normalized_parameters_as_results(self):
        with patch('stat_app.views.chart_service.plot_continuous_dist', return_value='') as chart:
            response = self.client.get('/lois-de-probabilite/', {'law': 'uniform_continuous', 'a': 10, 'b': 0, 'x1': 8, 'x2': 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(chart.call_args.args[1], response.context['law']['params'])

    def test_single_observation_renders_and_exports(self):
        session = self.client.session
        session['dataset'] = [5]
        session.save()
        for url in ['/', '/tendances-centrales/', '/tendances-variabilite/']:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.get('/export/excel/')
        self.assertEqual(response.status_code, 200)
        workbook = openpyxl.load_workbook(io.BytesIO(response.content))
        rows = dict((row[0], row[1]) for row in workbook['Synthèse Statistique'].iter_rows(min_row=4, values_only=True))
        self.assertEqual(rows['Variance Échantillon (s²)'], 'Non défini')
