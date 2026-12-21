"""Run regression checks against an isolated Django test database."""
import os


if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    import django
    django.setup()
    from django.core.management import call_command
    call_command('test',
        'accounts.tests.AccountTests.test_csv_and_xlsx_imports_remain_available_when_authorized',
        'accounts.tests.AccountTests.test_each_module_and_api_rejects_revoked_permissions',
        verbosity=2,
    )
