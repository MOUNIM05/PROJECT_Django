from functools import wraps

from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.views.decorators.cache import never_cache

ADMIN_GROUP = 'ADMINISTRATEUR'
STUDENT_GROUP = 'ÉTUDIANT'

# These are the only permissions editable through the student interface.
MODULES = (
    ('access_dashboard', 'Dashboard', 'stat_app:dashboard'),
    ('access_visualizations', 'Visualisation des données', 'stat_app:visualizations'),
    ('access_central', 'Tendances centrales', 'stat_app:central'),
    ('access_variability', 'Variabilité', 'stat_app:variability'),
    ('access_combinatorics', 'Analyse combinatoire', 'stat_app:combinatorics'),
    ('access_discrete', 'Probabilité discrète', 'stat_app:discrete'),
    ('access_conditional', 'Probabilité conditionnelle', 'stat_app:conditional'),
    ('access_distributions', 'Lois de probabilité', 'stat_app:distributions'),
    ('access_linear_algebra', 'Algèbre linéaire · Chapitre 3', 'linear_algebra:index'),
)
ACTIONS = (
    ('import_data', 'Importation Excel / CSV'),
    ('export_data', 'Exportation Excel'),
    ('download_charts', 'Téléchargement des graphiques'),
)
STUDENT_PERMISSIONS = tuple((code, label) for code, label, _ in MODULES) + ACTIONS


def is_administrator(user):
    return user.is_authenticated and user.is_active and (
        user.is_superuser or user.groups.filter(name=ADMIN_GROUP).exists()
    )


def module_required(*codenames, api=False):
    """Authenticate before checking permissions; JSON failures for existing APIs."""
    perms = tuple('accounts.' + name for name in codenames)

    def decorate(view):
        protected = permission_required(perms, raise_exception=True)(view)

        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if api:
                if not request.user.is_authenticated:
                    return JsonResponse({'success': False, 'error': 'Veuillez vous connecter.'}, status=401)
                if not request.user.has_perms(perms):
                    return JsonResponse({'success': False, 'error': 'Vous ne disposez pas de cet accès.'}, status=403)
            return protected(request, *args, **kwargs)

        return never_cache(wrapped if api else login_required(wrapped))
    return decorate


def administrator_required(permission='view_admin_dashboard'):
    def decorate(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if not is_administrator(request.user):
                raise PermissionDenied('Cet espace est réservé aux administrateurs.')
            return view(request, *args, **kwargs)
        return never_cache(login_required(permission_required(
            'accounts.' + permission, raise_exception=True
        )(wrapped)))
    return decorate
