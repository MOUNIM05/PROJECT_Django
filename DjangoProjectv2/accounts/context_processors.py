from django.conf import settings
from stat_app.services.data_service import get_active_dataset

from .access import MODULES, is_administrator


def email_available():
    return bool(settings.EMAIL_HOST)


def navigation(request):
    user = request.user
    links = []
    if user.is_authenticated:
        links = [
            {'code': code, 'label': label, 'url': url}
            for code, label, url in MODULES if user.has_perm('accounts.' + code)
        ]
    can_manage_data = user.is_authenticated and user.has_perm('accounts.access_dashboard')
    return {
        'module_links': links,
        'is_administrator': is_administrator(user),
        'email_available': email_available(),
        'can_manage_data': can_manage_data,
        'editor_dataset': get_active_dataset(request) if can_manage_data else [],
    }
