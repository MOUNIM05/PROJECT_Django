import sympy as sp

from .charts import build_chart


def matrix_latex(matrix, split=None):
    if split is not None and 0 < split < matrix.cols:
        columns = 'r' * split + '|' + 'r' * (matrix.cols - split)
        rows = [r' & '.join(sp.latex(matrix[i, j]) for j in range(matrix.cols)) for i in range(matrix.rows)]
        return r'\left[\begin{array}{' + columns + '}' + r'\\'.join(rows) + r'\end{array}\right]'
    return sp.latex(matrix, mat_delim='[', mat_str='matrix')


def result_context(topic, matrices, result, *, chart=True):
    split = result.meta.get('augmented_columns')
    context = {'title': result.title, 'message': result.message, 'kind': result.kind,
               'answer_latex': matrix_latex(result.answer) if isinstance(result.answer, sp.MatrixBase)
                               else sp.latex(result.answer) if result.answer is not None else None,
               'matrices': [{'name': name, 'latex': matrix_latex(matrix, split)} for name, matrix in result.matrices],
               'values': [{'name': name, 'latex': sp.latex(value),
                           'approx': sp.latex(sp.N(value, 6)) if value.is_number and not value.is_Integer and not value.has(sp.Float) else None}
                          for name, value in result.values],
               'steps': [{'title': step.title, 'text': step.text, 'latex': step.latex,
                          'matrix_latex': matrix_latex(step.matrix, split) if step.matrix is not None else None}
                         for step in result.steps], 'notes': result.notes, 'spaces': []}
    for space in result.meta.get('spaces', []):
        context['spaces'].append({'value_latex': sp.latex(space['value']), 'multiplicity': space['multiplicity'],
                                  'dimension': len(space['basis']), 'exact': result.meta['exact'],
                                  'vectors': [{'latex': matrix_latex(item['vector']), 'verified': item['verified'],
                                               'image_latex': matrix_latex(item['image']),
                                               'residual_latex': matrix_latex(item['residual'])}
                                              for item in space['basis']]})
    context['chart'], context['chart_caption'] = build_chart(topic, matrices, result) if chart else (None, '')
    return context
