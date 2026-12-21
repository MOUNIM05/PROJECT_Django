import io
import re

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.sessions.models import Session
from django.core import mail, signing
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .access import ADMIN_GROUP, MODULES, STUDENT_PERMISSIONS
from .middleware import LegacyDatasetMiddleware
from .models import PlatformSettings
from .views import assign_student

User = get_user_model()
PASSWORD = 'Study-Strong-Password-2026!'
NEW_PASSWORD = 'Another-Strong-Password-2027!'


class AccountTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user('responsable', 'admin@example.com', PASSWORD)
        cls.admin.groups.add(Group.objects.get(name=ADMIN_GROUP))
        cls.student = User.objects.create_user('ahmed', 'ahmed@example.com', PASSWORD)
        cls.other = User.objects.create_user('sara', 'sara@example.com', PASSWORD)
        assign_student(cls.student)
        assign_student(cls.other)

    def setUp(self):
        self.client.force_login(self.student)

    def grant(self, *codes):
        self.student.user_permissions.add(*Permission.objects.filter(
            content_type__app_label='accounts', codename__in=codes,
        ))

    def test_passwords_are_hashed_and_roles_seeded(self):
        self.assertNotEqual(self.student.password, PASSWORD)
        self.assertTrue(self.student.check_password(PASSWORD))
        self.assertTrue(self.admin.has_perm('accounts.manage_permissions'))
        self.assertFalse(self.student.has_perm('accounts.import_data'))
        self.assertEqual(Group.objects.get(name='ÉTUDIANT').permissions.count(), 0)

    def test_private_pages_and_apis_require_authentication(self):
        anonymous = Client()
        for _, _, name in MODULES:
            self.assertEqual(anonymous.get(reverse(name)).status_code, 302)
        self.assertEqual(anonymous.get('/profile/').status_code, 302)
        self.assertEqual(anonymous.get('/admin-dashboard/').status_code, 302)
        self.assertEqual(anonymous.post('/api/data/manual/').status_code, 401)
        self.assertEqual(anonymous.post('/api/excel/confirm/').status_code, 401)

    def test_login_redirects_by_role_and_rejects_open_redirect(self):
        client = Client()
        response = client.post('/login/', {'username': 'ahmed', 'password': PASSWORD, 'next': 'https://evil.example/'})
        self.assertRedirects(response, '/home/', fetch_redirect_response=False)
        self.assertRedirects(client.get('/home/'), '/', fetch_redirect_response=False)
        client.post('/logout/')
        client.post('/login/', {'username': 'responsable', 'password': PASSWORD})
        self.assertRedirects(client.get('/home/'), '/admin-dashboard/', fetch_redirect_response=False)

    def test_bad_and_inactive_credentials(self):
        client = Client()
        response = client.post('/login/', {'username': 'ahmed', 'password': 'incorrect'})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.student.is_active = False
        self.student.save()
        response = client.post('/login/', {'username': 'ahmed', 'password': PASSWORD})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', client.session)

    def test_login_rotates_session_and_preserves_own_data(self):
        client = Client()
        session = client.session
        session['dataset'] = [1, 2, 3]
        session.save()
        previous_key = session.session_key
        client.post('/login/', {'username': 'ahmed', 'password': PASSWORD})
        self.assertNotEqual(client.session.session_key, previous_key)
        self.assertEqual(client.session['dataset'], [1, 2, 3])

    def test_logout_is_post_only_and_invalidates_replayed_cookie(self):
        self.assertEqual(self.client.get('/logout/').status_code, 405)
        cookie = self.client.cookies[settings.SESSION_COOKIE_NAME].value
        self.client.post('/logout/')
        self.assertFalse(Session.objects.filter(session_key=cookie).exists())
        replay = Client()
        replay.cookies[settings.SESSION_COOKIE_NAME] = cookie
        self.assertEqual(replay.get('/profile/').status_code, 302)

    def test_csrf_required_on_login_logout_and_permission_changes(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post('/login/', {'username': 'ahmed', 'password': PASSWORD}).status_code, 403)
        client.force_login(self.admin)
        self.assertEqual(client.post('/logout/').status_code, 403)
        url = reverse('accounts:student_permissions', args=[self.student.pk])
        self.assertEqual(client.post(url, {'permissions': []}).status_code, 403)
        self.assertEqual(client.post('/api/data/manual/', {'data_text': '1,2,3'}).status_code, 403)

    def test_private_pages_disable_browser_caching(self):
        response = self.client.get('/profile/')
        self.assertIn('no-store', response['Cache-Control'])

    def test_registration_is_disabled_by_default_including_post(self):
        client = Client()
        self.assertEqual(client.get('/register/').status_code, 403)
        self.assertEqual(client.post('/register/', {}).status_code, 403)

    def test_registration_assigns_student_only_and_hashes_password(self):
        PlatformSettings.objects.filter(pk=1).update(registration_enabled=True)
        client = Client()
        response = client.post('/register/', {
            'username': 'newstudent', 'email': 'new@example.com', 'password1': PASSWORD,
            'password2': PASSWORD, 'is_staff': 'on', 'is_superuser': 'on',
            'groups': [Group.objects.get(name=ADMIN_GROUP).pk],
        })
        self.assertRedirects(response, '/login/')
        student = User.objects.get(username='newstudent')
        self.assertFalse(student.is_staff)
        self.assertFalse(student.is_superuser)
        self.assertFalse(student.has_perm('accounts.manage_permissions'))
        self.assertTrue(student.groups.filter(name='ÉTUDIANT').exists())
        self.assertTrue(student.check_password(PASSWORD))
        self.assertTrue(student.has_perm('accounts.access_dashboard'))

    def test_profile_ignores_privileged_fields_and_other_user_id(self):
        self.client.post('/profile/', {
            'first_name': 'Ahmed', 'last_name': 'Test', 'email': 'new-ahmed@example.com',
            'is_staff': True, 'is_superuser': True, 'username': 'sara', 'id': self.other.pk,
        })
        self.student.refresh_from_db()
        self.other.refresh_from_db()
        self.assertEqual(self.student.first_name, 'Ahmed')
        self.assertEqual(self.student.username, 'ahmed')
        self.assertEqual(self.other.email, 'sara@example.com')
        self.assertFalse(self.student.is_staff or self.student.is_superuser)

    def test_profile_rejects_duplicate_email(self):
        response = self.client.post('/profile/', {'first_name': 'Ahmed', 'last_name': '', 'email': 'SARA@example.com'})
        self.assertTrue(response.context['form'].errors.get('email'))

    def test_password_change_keeps_current_session_and_invalidates_others(self):
        other_session = Client()
        other_session.force_login(self.student)
        response = self.client.post('/password/change/', {
            'old_password': PASSWORD, 'new_password1': NEW_PASSWORD, 'new_password2': NEW_PASSWORD,
        })
        self.assertRedirects(response, '/password/change/done/')
        self.student.refresh_from_db()
        self.assertTrue(self.student.check_password(NEW_PASSWORD))
        self.assertEqual(self.client.get('/profile/').status_code, 200)
        self.assertEqual(other_session.get('/profile/').status_code, 302)

    def test_students_cannot_access_administration_even_with_admin_permission(self):
        self.grant('manage_permissions', 'manage_students', 'view_admin_dashboard', 'manage_platform')
        urls = ['/admin-dashboard/', '/admin-dashboard/students/', '/admin-dashboard/students/create/',
                '/admin-dashboard/settings/', '/admin-dashboard/roles/']
        urls += [reverse('accounts:' + name, args=[self.other.pk]) for name in
                 ['student_edit', 'student_permissions', 'student_toggle', 'student_reset_password']]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url, {}).status_code, 403)

    def test_staff_flag_alone_does_not_grant_custom_administration(self):
        self.student.is_staff = True
        self.student.save()
        self.assertEqual(self.client.get('/admin-dashboard/').status_code, 403)

    def test_admin_screens_and_student_create_edit(self):
        self.client.force_login(self.admin)
        for url in ['/admin-dashboard/', '/admin-dashboard/students/', '/admin-dashboard/students/create/',
                    '/admin-dashboard/roles/', '/admin-dashboard/settings/']:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        response = self.client.post('/admin-dashboard/students/create/', {
            'username': 'created', 'email': 'created@example.com', 'password1': PASSWORD, 'password2': PASSWORD,
        })
        self.assertEqual(response.status_code, 302)
        created = User.objects.get(username='created')
        self.assertTrue(created.check_password(PASSWORD))
        self.assertFalse(created.is_staff)
        url = reverse('accounts:student_edit', args=[created.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.post(url, {'first_name': 'Nouveau', 'last_name': 'Nom', 'email': created.email, 'is_active': 'on'})
        created.refresh_from_db()
        self.assertEqual(created.first_name, 'Nouveau')

    def test_admin_cannot_target_admin_accounts_through_student_urls(self):
        self.client.force_login(self.admin)
        root = User.objects.create_superuser('root', 'root@example.com', PASSWORD)
        assign_student(root)  # Even malformed double-role membership is protected.
        for name in ['student_edit', 'student_permissions', 'student_toggle', 'student_reset_password']:
            url = reverse('accounts:' + name, args=[root.pk])
            self.assertEqual(self.client.post(url, {}).status_code, 404)

    def test_admin_without_management_permission_is_denied(self):
        self.client.force_login(self.admin)
        group = Group.objects.get(name=ADMIN_GROUP)
        permission = Permission.objects.get(content_type__app_label='accounts', codename='manage_permissions')
        group.permissions.remove(permission)
        self.assertEqual(self.client.post(reverse('accounts:student_permissions', args=[self.student.pk]), {}).status_code, 403)

    def test_permissions_update_applies_to_existing_student_session(self):
        administrator = Client()
        administrator.force_login(self.admin)
        url = reverse('accounts:student_permissions', args=[self.student.pk])
        self.assertEqual(administrator.get(url).status_code, 200)
        response = administrator.post(url, {'permissions': ['access_visualizations', 'import_data']})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get('/').status_code, 403)
        self.assertEqual(self.client.post('/api/data/manual/', {'data_text': '1,2,3'}).status_code, 403)
        self.assertEqual(self.client.get('/export/excel/').status_code, 403)
        self.assertEqual(self.client.get('/visualisations/telecharger/histogram/').status_code, 403)
        self.assertRedirects(self.client.get('/home/'), '/visualisations/', fetch_redirect_response=False)
        administrator.post(url, {'permissions': []})
        self.assertEqual(self.client.get('/visualisations/').status_code, 403)
        self.assertRedirects(self.client.get('/home/'), '/profile/')

    def test_permission_form_rejects_arbitrary_auth_permissions(self):
        self.client.force_login(self.admin)
        url = reverse('accounts:student_permissions', args=[self.student.pk])
        response = self.client.post(url, {'permissions': ['manage_permissions', 'auth.change_user']})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertFalse(User.objects.get(pk=self.student.pk).has_perm('accounts.manage_permissions'))

    def test_shared_group_permissions_cannot_be_silently_revoked(self):
        group = Group.objects.create(name='Groupe pédagogique partagé')
        permission = Permission.objects.get(content_type__app_label='accounts', codename='access_central')
        group.permissions.add(permission)
        self.student.groups.add(group)
        self.client.force_login(self.admin)
        url = reverse('accounts:student_permissions', args=[self.student.pk])
        response = self.client.post(url, {'permissions': []})
        self.assertTrue(response.context['form'].errors)
        self.assertTrue(group.permissions.filter(pk=permission.pk).exists())

    def test_each_module_and_api_rejects_revoked_permissions(self):
        self.student.user_permissions.clear()
        for _, _, name in MODULES:
            self.assertEqual(self.client.get(reverse(name)).status_code, 403, name)
        for path in ['manual', 'add', 'edit', 'delete', 'clear', 'preset']:
            self.assertEqual(self.client.post('/api/data/' + path + '/').status_code, 403)
        for path in ['preview', 'confirm']:
            self.assertEqual(self.client.post('/api/excel/' + path + '/').status_code, 403)
        self.assertEqual(self.client.get('/export/excel/').status_code, 403)
        self.assertEqual(self.client.get('/visualisations/telecharger/histogram/').status_code, 403)

    def test_platform_registration_toggle_requires_permission(self):
        self.client.force_login(self.admin)
        self.client.post('/admin-dashboard/settings/', {'registration_enabled': 'on'})
        self.assertTrue(PlatformSettings.load().registration_enabled)
        self.client.post('/admin-dashboard/settings/', {})
        self.assertFalse(PlatformSettings.load().registration_enabled)

    def test_deactivation_blocks_already_open_student_session(self):
        administrator = Client()
        administrator.force_login(self.admin)
        url = reverse('accounts:student_toggle', args=[self.student.pk])
        self.assertEqual(administrator.get(url).status_code, 405)
        administrator.post(url)
        self.assertEqual(self.client.get('/profile/').status_code, 302)
        self.assertEqual(self.client.post('/api/data/manual/').status_code, 401)
        administrator.post(url)
        self.assertEqual(self.client.get('/profile/').status_code, 302)

    def test_legacy_cookie_migration_never_accepts_authentication_keys(self):
        client = Client()
        cookie = signing.dumps({
            'dataset': [21, 42], 'dataset_source': 'Ancien fichier',
            '_auth_user_id': str(self.admin.pk), '_auth_user_backend': 'django.contrib.auth.backends.ModelBackend',
            '_auth_user_hash': self.admin.get_session_auth_hash(),
        }, key=LegacyDatasetMiddleware.legacy_key, salt='django.contrib.sessions.backends.signed_cookies')
        client.cookies[settings.SESSION_COOKIE_NAME] = cookie
        self.assertEqual(client.get('/profile/').status_code, 302)
        self.assertEqual(client.session['dataset'], [21, 42])
        self.assertNotIn('_auth_user_id', client.session)
        self.assertNotEqual(client.cookies[settings.SESSION_COOKIE_NAME].value, cookie)

    def test_legacy_cookie_bad_signature_is_ignored(self):
        client = Client()
        client.cookies[settings.SESSION_COOKIE_NAME] = 'invalid:signature'
        self.assertEqual(client.get('/login/').status_code, 200)
        self.assertNotIn('dataset', client.session)

    def test_legacy_compressed_cookie_is_bounded_and_preserves_valid_data(self):
        client = Client()
        for values, expected in [([42] * 100, True), ([42] * 100000, False)]:
            cookie = signing.dumps({'dataset': values}, key=LegacyDatasetMiddleware.legacy_key,
                                   salt='django.contrib.sessions.backends.signed_cookies', compress=True)
            client.cookies[settings.SESSION_COOKIE_NAME] = cookie
            self.assertEqual(client.get('/login/').status_code, 200)
            self.assertEqual('dataset' in client.session, expected)
            client = Client()

    def test_data_is_isolated_between_students_and_logout_clears_it(self):
        self.client.post('/api/data/manual/', {'data_text': '111,222,333'})
        other = Client()
        other.force_login(self.other)
        self.assertNotIn('dataset', other.session)
        self.client.post('/logout/')
        self.client.post('/login/', {'username': 'sara', 'password': PASSWORD})
        self.assertNotIn('dataset', self.client.session)

    def test_clear_dataset_stays_empty(self):
        self.client.post('/api/data/clear/')
        response = self.client.get('/')
        self.assertEqual(response.context['dataset'], [])
        self.assertEqual(response.context['dataset_count'], 0)

    def test_existing_modules_and_exports_work_with_permissions(self):
        self.grant(*[code for code, _ in STUDENT_PERMISSIONS])
        for _, _, name in MODULES:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        response = self.client.get('/export/excel/')
        self.assertEqual(response.status_code, 200)
        import openpyxl
        workbook = openpyxl.load_workbook(io.BytesIO(response.content))
        self.assertIn('Données Brutes', workbook.sheetnames)
        from stat_app.services.visualization_service import CHART_METADATA
        for chart in CHART_METADATA:
            response = self.client.get('/visualisations/telecharger/' + chart + '/')
            self.assertEqual(response.status_code, 200, chart)
            self.assertTrue(response.content.startswith(b'\x89PNG'), chart)

    def test_csv_and_xlsx_imports_remain_available_when_authorized(self):
        self.grant('import_data')
        csv = SimpleUploadedFile('notes.csv', b'note,age\n14,20\n18,21\n', content_type='text/csv')
        self.assertTrue(self.client.post('/api/excel/preview/', {'file': csv}).json()['success'])
        csv.seek(0)
        self.assertTrue(self.client.post('/api/excel/confirm/', {'file': csv, 'column_name': 'note'}).json()['success'])
        self.assertEqual(self.client.session['dataset'], [14, 18])
        import openpyxl
        workbook = openpyxl.Workbook()
        workbook.active.append(['valeur'])
        workbook.active.append([27])
        buf = io.BytesIO()
        workbook.save(buf)
        file = SimpleUploadedFile('notes.xlsx', buf.getvalue())
        self.assertTrue(self.client.post('/api/excel/preview/', {'file': file}).json()['success'])
        file.seek(0)
        self.assertTrue(self.client.post('/api/excel/confirm/', {'file': file, 'column_name': 'valeur'}).json()['success'])
        self.assertEqual(self.client.session['dataset'], [27])

    def test_forbidden_actions_are_absent_from_navigation(self):
        response = self.client.get('/profile/')
        self.assertNotContains(response, 'href="/admin-dashboard/"')
        self.assertNotContains(response, 'href="/export/excel/"')
        self.assertNotContains(response, 'id="tabBtnExcel"')

    @override_settings(EMAIL_HOST='')
    def test_password_reset_unavailable_without_email(self):
        self.assertEqual(Client().get('/password/reset/').status_code, 503)
        self.client.force_login(self.admin)
        self.client.post(reverse('accounts:student_reset_password', args=[self.student.pk]))
        self.student.refresh_from_db()
        self.assertTrue(self.student.check_password(PASSWORD))

    @override_settings(EMAIL_HOST='smtp.example.com', EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_password_reset_email_token_is_single_use(self):
        client = Client()
        response = client.post('/password/reset/', {'email': self.student.email})
        self.assertRedirects(response, '/password/reset/sent/')
        self.assertEqual(len(mail.outbox), 1)
        link = re.search(r'https?://[^\s]+(/password/reset/[^\s]+)', mail.outbox[0].body)
        self.assertIsNotNone(link)
        token_path = link.group(1)
        response = client.get(token_path)
        self.assertEqual(response.status_code, 302)
        confirm_path = response.url
        self.assertTrue(client.get(confirm_path).context['validlink'])
        response = client.post(confirm_path, {'new_password1': NEW_PASSWORD, 'new_password2': NEW_PASSWORD})
        self.assertRedirects(response, '/password/reset/complete/')
        self.student.refresh_from_db()
        self.assertTrue(self.student.check_password(NEW_PASSWORD))
        self.assertFalse(Client().get(token_path).context['validlink'])
        self.assertEqual(self.client.get('/profile/').status_code, 302)

    @override_settings(EMAIL_HOST='smtp.example.com', EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_admin_password_reset_sends_email_without_changing_password(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse('accounts:student_reset_password', args=[self.student.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.student.email])
        self.student.refresh_from_db()
        self.assertTrue(self.student.check_password(PASSWORD))

    @override_settings(EMAIL_HOST='smtp.example.com', EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_unknown_email_has_same_public_response(self):
        client = Client()
        first = client.post('/password/reset/', {'email': 'unknown@example.com'})
        self.assertEqual(len(mail.outbox), 0)
        second = client.post('/password/reset/', {'email': self.student.email})
        self.assertEqual(first.status_code, second.status_code)
        self.assertEqual(first.url, second.url)
