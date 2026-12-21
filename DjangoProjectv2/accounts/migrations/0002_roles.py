from django.db import migrations


def initialize_roles(apps, schema_editor):
    alias = schema_editor.connection.alias
    Permission = apps.get_model('auth', 'Permission')
    Group = apps.get_model('auth', 'Group')
    ContentType = apps.get_model('contenttypes', 'ContentType')
    PlatformSettings = apps.get_model('accounts', 'PlatformSettings')
    content_type, _ = ContentType.objects.using(alias).get_or_create(app_label='accounts', model='platformsettings')
    permissions = []
    for code, name in PlatformSettings._meta.permissions:
        permission, _ = Permission.objects.using(alias).get_or_create(
            content_type=content_type, codename=code, defaults={'name': name}
        )
        permissions.append(permission)
    administrators, _ = Group.objects.using(alias).get_or_create(name='ADMINISTRATEUR')
    administrators.permissions.add(*permissions)
    # Role membership is separate from individual module permissions.
    Group.objects.using(alias).get_or_create(name='ÉTUDIANT')
    PlatformSettings.objects.using(alias).get_or_create(pk=1)


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0001_initial'),
        ('auth', '0012_alter_user_first_name_max_length'),
        ('contenttypes', '0002_remove_content_type_name'),
    ]
    operations = [migrations.RunPython(initialize_roles, migrations.RunPython.noop)]
