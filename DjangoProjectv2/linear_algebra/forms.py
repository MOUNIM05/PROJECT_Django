from django import forms
import sympy as sp

from .content import MATRIX_KEYS, SQUARE_TOPICS, TOPICS, VECTOR_KEYS
from .services.parsing import MAX_EIGEN_SIZE, MAX_SIZE, MathInputError, parse_scalar


class ExactNumberField(forms.CharField):
    def clean(self, value):
        value = super().clean(value)
        try:
            return parse_scalar(value)
        except MathInputError as error:
            raise forms.ValidationError(str(error)) from None


class CalculatorForm(forms.Form):
    """Grilles dynamiques bornées, utilisables aussi sans JavaScript."""
    def __init__(self, topic, data=None, *, initial_payload=None, **kwargs):
        if topic not in TOPICS:
            raise ValueError('Partie inconnue.')
        self.topic = topic
        self.limit = MAX_EIGEN_SIZE if topic == 'valeurs-propres' else MAX_SIZE
        payload = initial_payload or TOPICS[topic]['example']
        if data is not None:
            data = data.copy()
        super().__init__(data=data, **kwargs)
        self.dimensions = {}
        self.editors = []
        for key in MATRIX_KEYS[topic]:
            initial = payload[key]
            vector = key in VECTOR_KEYS.get(topic, set())
            square = topic in SQUARE_TOPICS
            defaults = {'rows': len(initial), 'cols': len(initial[0])}
            if square and data is not None and data.get('action') == 'resize':
                data[f'{key}_cols'] = data.get(f'{key}_rows', defaults['rows'])
            counts = {}
            for axis, default in defaults.items():
                name = f'{key}_{axis}'
                widget = forms.HiddenInput() if axis == 'cols' and (vector or square) else forms.Select(
                    choices=[(i, i) for i in range(1, self.limit + 1)], attrs={'class': 'la-dimension'})
                self.fields[name] = forms.IntegerField(min_value=1, max_value=1 if axis == 'cols' and vector else self.limit,
                                                       initial=default, widget=widget,
                                                       label='Lignes' if axis == 'rows' else 'Colonnes')
                try:
                    value = int(data.get(name, default)) if data is not None else default
                except (ValueError, TypeError):
                    value = default
                counts[axis] = value if 1 <= value <= self.limit else default
            if vector:
                counts['cols'] = 1
            self.dimensions[key] = counts
            cells = []
            for i in range(counts['rows']):
                for j in range(counts['cols']):
                    name = f'{key}_{i}_{j}'
                    value = initial[i][j] if i < len(initial) and j < len(initial[0]) else '0'
                    if data is not None and data.get('action') == 'resize' and name not in data:
                        data[name] = '0'
                    self.fields[name] = ExactNumberField(initial=value, max_length=64,
                        label=f'{key.upper()}, ligne {i + 1}, colonne {j + 1}',
                        widget=forms.TextInput(attrs={'class': 'la-cell', 'autocomplete': 'off', 'spellcheck': 'false',
                                                      'aria-label': f'{key.upper()}, ligne {i + 1}, colonne {j + 1}',
                                                      'aria-describedby': 'coefficient-help',
                                                      'data-row': i, 'data-col': j}))
                    cells.append(self[name])
            self.editors.append({'key': key, 'label': ('Vecteur ' if vector else 'Matrice ') + key.upper(),
                                 'rows_field': self[f'{key}_rows'], 'cols_field': self[f'{key}_cols'],
                                 'rows': counts['rows'], 'cols': counts['cols'], 'cells': cells,
                                 'vector': vector, 'square': square, 'limit': self.limit})

    def clean(self):
        data = super().clean()
        if self.errors:
            return data
        matrices = {}
        for key, counts in self.dimensions.items():
            if self.topic in SQUARE_TOPICS and data[f'{key}_rows'] != data[f'{key}_cols']:
                raise forms.ValidationError('Une matrice carrée doit avoir autant de lignes que de colonnes.')
            matrices[key] = sp.Matrix([[data[f'{key}_{i}_{j}'] for j in range(counts['cols'])]
                                      for i in range(counts['rows'])])
        if self.topic == 'gauss' and matrices['a'].rows != matrices['b'].rows:
            raise forms.ValidationError('A et B doivent avoir le même nombre de lignes.')
        if self.topic == 'matrice-vecteur' and matrices['a'].cols != matrices['v'].rows:
            raise forms.ValidationError('Le nombre de colonnes de A doit égaler le nombre de coordonnées de v.')
        if self.topic == 'matrice-matrice' and matrices['a'].cols != matrices['b'].rows:
            raise forms.ValidationError('Le nombre de colonnes de A doit égaler le nombre de lignes de B.')
        if self.topic == 'produit-scalaire' and matrices['u'].rows != matrices['v'].rows:
            raise forms.ValidationError('Les vecteurs u et v doivent avoir la même dimension.')
        data['matrices'] = matrices
        return data


class ExerciseAnswerForm(forms.Form):
    def __init__(self, exercise, data=None, **kwargs):
        super().__init__(data=data, auto_id=f"id_{exercise['id']}_%s", **kwargs)
        if exercise['answer_type'] == 'classification':
            self.fields['answer'] = forms.ChoiceField(label='Votre réponse', choices=[('', 'Choisir une réponse')] + exercise['choices'],
                                                      widget=forms.Select(attrs={'class': 'la-answer'}))
        else:
            self.fields['answer'] = ExactNumberField(label='Votre réponse exacte', max_length=64,
                widget=forms.TextInput(attrs={'class': 'la-answer', 'placeholder': 'Ex. : 2, -1/2, sqrt(2)', 'autocomplete': 'off'}))


def form_data_from_payload(topic, payload):
    """Convertit un objet JSON de matrices en données du formulaire commun."""
    if not isinstance(payload, dict):
        raise MathInputError('Le corps JSON doit être un objet contenant les matrices.')
    data = {}
    limit = MAX_EIGEN_SIZE if topic == 'valeurs-propres' else MAX_SIZE
    for key in MATRIX_KEYS[topic]:
        values = payload.get(key)
        if (not isinstance(values, list) or not 1 <= len(values) <= limit
                or not isinstance(values[0], list) or not 1 <= len(values[0]) <= limit
                or any(not isinstance(row, list) or len(row) != len(values[0]) for row in values)):
            raise MathInputError(f'La matrice {key.upper()} doit être rectangulaire, de taille 1 à {limit}.')
        data[f'{key}_rows'], data[f'{key}_cols'] = str(len(values)), str(len(values[0]))
        for i, row in enumerate(values):
            for j, value in enumerate(row):
                data[f'{key}_{i}_{j}'] = str(value)
    return data
