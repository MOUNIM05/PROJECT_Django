import sympy as sp

from .calculations import calculate, is_zero
from .parsing import parse_matrix, parse_scalar
from .presentation import result_context


def grade(exercise, answer, topic):
    if exercise['answer_type'] == 'classification':
        correct = answer in exercise['expected']
        labels = dict(exercise['choices'])
        expected = r'\text{' + labels[exercise['expected'][0]] + '}'
    else:
        expected_values = [parse_scalar(value) for value in exercise['expected']]
        correct = any(is_zero(answer - value) for value in expected_values)
        expected = r'\;\text{ ou }\;'.join(sp.latex(value) for value in expected_values)
    matrices = {key: parse_matrix(values, key.upper()) for key, values in exercise['payload'].items()}
    return {'correct': correct, 'expected_latex': expected, 'explanation': exercise['explanation'],
            'worked': result_context(topic, matrices, calculate(topic, matrices), chart=False)}
