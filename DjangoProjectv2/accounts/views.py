from datetime import timedelta
import logging

from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm
from django.contrib.auth.models import Group, Permission
from django.contrib.auth import views as auth_views
from django.contrib.sessions.models import Session
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_http_methods

from .access import ADMIN_GROUP, STUDENT_GROUP, MODULES, administrator_required, is_administrator
from .context_processors import email_available
from .forms import ProfileForm, StudentCreateForm, StudentEditForm, StudentPermissionsForm, PlatformSettingsForm
from .models import PlatformSettings

User = get_user_model()
logger = logging.getLogger(__name__)


def student_accounts():
    # An administrator must never be editable through a student URL.
    return User.objects.filter(groups__name=STUDENT_GROUP, is_staff=False, is_superuser=False).exclude(
        groups__name=ADMIN_GROUP
    ).distinct()


def assign_student(user):
    user.groups.add(Group.objects.get(name=STUDENT_GROUP))
    user.user_permissions.add(*Permission.objects.filter(
        content_type__app_label='accounts', content_type__model='platformsettings',
        codename__in=[code for code, _, _ in MODULES],
    ))


def revoke_sessions(user):
    keys = [
        session.session_key
        for session in Session.objects.filter(expire_date__gt=timezone.now()).iterator()
        if session.get_decoded().get('_auth_user_id') == str(user.pk)
    ]
    if keys:
        Session.objects.filter(session_key__in=keys).delete()


@never_cache
@login_required
def home(request):
    if is_administrator(request.user) and request.user.has_perm('accounts.view_admin_dashboard'):
        return redirect('accounts:admin_dashboard')
    for code, _, url in MODULES:
        if request.user.has_perm('accounts.' + code):
            return redirect(url)
    return redirect('accounts:profile')


@never_cache
@require_http_methods(['GET', 'POST'])
def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:home')
    form = AuthenticationForm(request, data=request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        # AuthenticationForm calls authenticate(); login rotates the session ID.
        login(request, form.get_user())
        next_url = request.POST.get('next', '')
        if url_has_allowed_host_and_scheme(next_url, {request.get_host()}, require_https=request.is_secure()):
            return redirect(next_url)
        return redirect('accounts:home')
    return render(request, 'accounts/login.html', {
        'form': form, 'next': request.POST.get('next', request.GET.get('next', '')),
        'registration_enabled': PlatformSettings.load().registration_enabled,
    })


@never_cache
@require_POST
def logout_view(request):
    logout(request)  # Flushes the database session, including this user's dataset.
    messages.success(request, 'Vous avez été déconnecté en toute sécurité.')
    return redirect('accounts:login')


@never_cache
@require_http_methods(['GET', 'POST'])
def register(request):
    if request.user.is_authenticated:
        return redirect('accounts:home')
    if not PlatformSettings.load().registration_enabled:
        raise PermissionDenied('Les inscriptions sont actuellement fermées. Contactez votre administrateur.')
    form = StudentCreateForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            user = form.save()
            assign_student(user)
        messages.success(request, 'Votre compte étudiant a été créé. Vous pouvez vous connecter.')
        return redirect('accounts:login')
    return render(request, 'accounts/auth_form.html', {'form': form, 'heading': 'Créer mon compte étudiant', 'submit_label': 'Créer mon compte'})


@never_cache
@login_required
@require_http_methods(['GET', 'POST'])
def profile(request):
    form = ProfileForm(request.POST if request.method == 'POST' else None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Votre profil a été mis à jour.')
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'form': form})


class EmailConfiguredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not email_available():
            return render(request, 'accounts/auth_notice.html', {
                'heading': 'Réinitialisation indisponible',
                'notice': 'L’envoi d’emails n’est pas configuré. Contactez votre administrateur.',
            }, status=503)
        return super().dispatch(request, *args, **kwargs)


class PasswordResetView(EmailConfiguredMixin, auth_views.PasswordResetView):
    template_name = 'accounts/auth_form.html'
    email_template_name = 'accounts/password_reset_email.txt'
    subject_template_name = 'accounts/password_reset_subject.txt'
    success_url = reverse_lazy('accounts:password_reset_done')
    extra_context = {'heading': 'Mot de passe oublié', 'submit_label': 'Envoyer le lien sécurisé'}

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except Exception:
            # Same result for existing and unknown addresses; no account enumeration.
            logger.exception('Échec de l’envoi du message de réinitialisation')
            return redirect(self.success_url)


@administrator_required()
def admin_dashboard(request):
    students = student_accounts()
    return render(request, 'accounts/admin_dashboard.html', {
        'student_count': students.count(), 'active_count': students.filter(is_active=True).count(),
        'inactive_count': students.filter(is_active=False).count(),
        'recent_count': students.filter(date_joined__gte=timezone.now() - timedelta(days=30)).count(),
        'session_count': Session.objects.filter(expire_date__gt=timezone.now()).count(),
        'platform': PlatformSettings.load(),
    })


@administrator_required('manage_students')
def students(request):
    query = request.GET.get('q', '').strip()
    users = student_accounts().order_by('username')
    if query:
        users = users.filter(Q(username__icontains=query) | Q(first_name__icontains=query) |
                             Q(last_name__icontains=query) | Q(email__icontains=query))
    page = Paginator(users, 20).get_page(request.GET.get('page'))
    return render(request, 'accounts/students.html', {'page_obj': page, 'query': query})


@administrator_required('manage_students')
@require_http_methods(['GET', 'POST'])
def student_create(request):
    form = StudentCreateForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            user = form.save()
            assign_student(user)
        messages.success(request, 'Le compte étudiant a été créé.')
        return redirect('accounts:student_edit', pk=user.pk)
    return render(request, 'accounts/student_form.html', {'form': form, 'heading': 'Créer un étudiant'})


@administrator_required('manage_students')
@require_http_methods(['GET', 'POST'])
def student_edit(request, pk):
    student = get_object_or_404(student_accounts(), pk=pk)
    was_active = student.is_active
    form = StudentEditForm(request.POST if request.method == 'POST' else None, instance=student)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            form.save()
            if was_active and not student.is_active:
                revoke_sessions(student)
        messages.success(request, 'Les informations du compte ont été mises à jour.')
        return redirect('accounts:students')
    return render(request, 'accounts/student_form.html', {'form': form, 'student': student, 'heading': 'Modifier un étudiant'})


@administrator_required('manage_students')
@require_POST
def student_toggle(request, pk):
    with transaction.atomic():
        student = get_object_or_404(student_accounts().select_for_update(), pk=pk)
        student.is_active = not student.is_active
        student.save(update_fields=['is_active'])
        if not student.is_active:
            revoke_sessions(student)
    messages.success(request, 'Le compte a été activé.' if student.is_active else 'Le compte a été désactivé.')
    return redirect('accounts:students')


@administrator_required('manage_permissions')
@require_http_methods(['GET', 'POST'])
def student_permissions(request, pk):
    student = get_object_or_404(student_accounts(), pk=pk)
    form = StudentPermissionsForm(request.POST if request.method == 'POST' else None, student=student)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            form.save()
        messages.success(request, 'Les permissions sont enregistrées et appliquées dès la prochaine requête.')
        return redirect('accounts:student_permissions', pk=pk)
    return render(request, 'accounts/permissions.html', {'form': form, 'student': student})


@administrator_required('manage_students')
@require_POST
def student_reset_password(request, pk):
    student = get_object_or_404(student_accounts(), pk=pk)
    if not email_available():
        messages.error(request, 'Configurez l’envoi d’emails pour envoyer un lien sécurisé.')
    elif not student.is_active or not student.has_usable_password() or not student.email:
        messages.error(request, 'Le compte doit être actif et disposer d’une adresse email et d’un mot de passe utilisable.')
    elif User.objects.filter(email__iexact=student.email).exclude(pk=student.pk).exists():
        messages.error(request, 'Cette adresse email est partagée. Corrigez-la avant de réinitialiser le compte.')
    else:
        form = PasswordResetForm({'email': student.email})
        if form.is_valid():
            try:
                form.save(request=request, use_https=request.is_secure(),
                          email_template_name='accounts/password_reset_email.txt',
                          subject_template_name='accounts/password_reset_subject.txt')
            except Exception:
                logger.exception('Échec de la réinitialisation administrateur')
                messages.error(request, 'L’email n’a pas pu être envoyé. Vérifiez la configuration email.')
            else:
                messages.success(request, 'Un lien à usage unique a été envoyé à l’étudiant.')
    return redirect('accounts:student_edit', pk=pk)


@administrator_required('manage_platform')
@require_http_methods(['GET', 'POST'])
def platform_settings(request):
    form = PlatformSettingsForm(request.POST if request.method == 'POST' else None, instance=PlatformSettings.load())
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Les paramètres ont été enregistrés.')
        return redirect('accounts:admin_dashboard')
    return render(request, 'accounts/student_form.html', {'form': form, 'heading': 'Paramètres des inscriptions'})


@administrator_required()
def roles(request):
    return render(request, 'accounts/roles.html', {
        'roles': Group.objects.filter(name__in=[ADMIN_GROUP, STUDENT_GROUP]).prefetch_related('permissions', 'user_set'),
    })


def permission_denied_view(request, exception):
    return render(request, 'accounts/403.html', {
        'denied_reason': str(exception) or 'Contactez votre administrateur pour vérifier les accès de votre compte.',
    }, status=403)
