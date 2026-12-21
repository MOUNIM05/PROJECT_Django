"""Run regression checks against an isolated Django test database."""
import os


if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    import django
    django.setup()
    from django.core.management import call_command
    call_command('test',
        'accounts.tests.AccountTests.test_existing_modules_and_exports_work_with_permissions',
        'accounts.tests.AccountTests.test_data_is_isolated_between_students_and_logout_clears_it',
        'accounts.tests.AccountTests.test_clear_dataset_stays_empty',
        verbosity=2,
    )
