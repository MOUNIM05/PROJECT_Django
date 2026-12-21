from functools import lru_cache
import json

from django.http import Http404, JsonResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from accounts.access import module_required
from .content import TOPICS, topic_cards
from .forms import CalculatorForm, ExerciseAnswerForm, form_data_from_payload
from .services.calculations import calculate
from .services.exercises import grade
from .services.parsing import MathInputError, parse_matrix
from .services.presentation import result_context


def get_topic(slug):
    if slug not in TOPICS:
        raise Http404('Cette partie du chapitre n’existe pas.')
    return TOPICS[slug]


@lru_cache(maxsize=7)
def worked_example(slug):
    matrices = {key: parse_matrix(values, key.upper()) for key, values in TOPICS[slug]['example'].items()}
    return result_context(slug, matrices, calculate(slug, matrices))


def lesson_context(slug, form=None, result=None, exercise_id=None, answer_form=None, feedback=None):
    topic = get_topic(slug)
    cards = topic_cards()
    position = list(TOPICS).index(slug)
    exercises = []
    for exercise in topic['exercises']:
        active = exercise_id == exercise['id']
        exercises.append({'id': exercise['id'], 'question': exercise['question'],
                          'form': answer_form if active else ExerciseAnswerForm(exercise),
                          'feedback': feedback if active else None})
    return {'topic': topic, 'topic_slug': slug, 'topics': cards, 'form': form or CalculatorForm(slug),
            'result': result, 'example': worked_example(slug), 'exercises': exercises,
            'presets': [{'label': label, 'payload': payload} for label, payload in topic['presets']],
            'exercise_payloads': {exercise['id']: exercise['payload'] for exercise in topic['exercises']},
            'previous_topic': cards[position - 1] if position else None,
            'next_topic': cards[position + 1] if position + 1 < len(cards) else None,
            'active_category': 'linear_algebra'}


@module_required('access_linear_algebra')
@require_GET
def index(request):
    return render(request, 'linear_algebra/index.html', {'topics': topic_cards(), 'active_category': 'linear_algebra'})


@module_required('access_linear_algebra')
@require_http_methods(['GET', 'POST'])
def lesson(request, topic):
    content = get_topic(topic)
    if request.method == 'GET':
        return render(request, 'linear_algebra/lesson.html', lesson_context(topic))
    if 'preset' in request.POST:
        try:
            position = int(request.POST['preset'])
            if not 0 <= position < len(content['presets']):
                raise ValueError
        except (ValueError, TypeError):
            return render(request, 'linear_algebra/lesson.html', lesson_context(topic), status=400)
        payload = content['presets'][position][1]
        return render(request, 'linear_algebra/lesson.html', lesson_context(
            topic, form=CalculatorForm(topic, initial_payload=payload)))
    action = request.POST.get('action', 'calculate')
    if action == 'exercise':
        exercise = next((item for item in content['exercises'] if item['id'] == request.POST.get('exercise_id')), None)
        if exercise is None:
            raise Http404('Exercice inconnu.')
        form = ExerciseAnswerForm(exercise, request.POST)
        feedback = grade(exercise, form.cleaned_data['answer'], topic) if form.is_valid() else None
        return render(request, 'linear_algebra/lesson.html', lesson_context(
            topic, exercise_id=exercise['id'], answer_form=form, feedback=feedback))
    form = CalculatorForm(topic, request.POST)
    result = None
    if action == 'calculate' and form.is_valid():
        try:
            matrices = form.cleaned_data['matrices']
            result = result_context(topic, matrices, calculate(topic, matrices))
        except MathInputError as error:
            form.add_error(None, str(error))
    elif action not in ('calculate', 'resize'):
        return render(request, 'linear_algebra/lesson.html', lesson_context(topic, form=form), status=400)
    return render(request, 'linear_algebra/lesson.html', lesson_context(topic, form=form, result=result))


def request_data(request):
    if request.content_type == 'application/json':
        if len(request.body) > 32_000:
            raise MathInputError('Requête trop volumineuse pour ce calculateur pédagogique.')
        try:
            data = json.loads(request.body)
        except (ValueError, UnicodeError, RecursionError):
            raise MathInputError('Le corps JSON est invalide.') from None
        if not isinstance(data, dict):
            raise MathInputError('Le corps JSON doit être un objet.')
        return data
    return request.POST


def form_failure(form):
    return JsonResponse({'success': False, 'errors': form.errors.get_json_data(),
                         'error': 'Vérifiez les dimensions et les coefficients indiqués.'}, status=400)


@module_required('access_linear_algebra', api=True)
@require_POST
def calculate_api(request, topic):
    get_topic(topic)
    try:
        data = request_data(request)
        if request.content_type == 'application/json':
            data = form_data_from_payload(topic, data)
        form = CalculatorForm(topic, data)
        if not form.is_valid():
            return form_failure(form)
        matrices = form.cleaned_data['matrices']
        result = result_context(topic, matrices, calculate(topic, matrices))
    except MathInputError as error:
        return JsonResponse({'success': False, 'error': str(error)}, status=400)
    html = render_to_string('linear_algebra/_result.html', {'result': result}, request=request)
    return JsonResponse({'success': True, 'html': html, 'result': result})


@module_required('access_linear_algebra', api=True)
@require_POST
def exercise_api(request, topic):
    content = get_topic(topic)
    try:
        data = request_data(request)
    except MathInputError as error:
        return JsonResponse({'success': False, 'error': str(error)}, status=400)
    exercise = next((item for item in content['exercises'] if item['id'] == data.get('exercise_id')), None)
    if exercise is None:
        return JsonResponse({'success': False, 'error': 'Exercice inconnu pour cette partie du cours.'}, status=400)
    form = ExerciseAnswerForm(exercise, data)
    if not form.is_valid():
        return form_failure(form)
    feedback = grade(exercise, form.cleaned_data['answer'], topic)
    html = render_to_string('linear_algebra/_feedback.html', {'feedback': feedback}, request=request)
    return JsonResponse({'success': True, 'correct': feedback['correct'], 'html': html})
