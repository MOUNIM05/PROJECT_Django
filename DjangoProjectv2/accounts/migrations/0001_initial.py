from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [migrations.CreateModel(
        name='PlatformSettings',
        fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('registration_enabled', models.BooleanField(default=False, verbose_name='Autoriser les inscriptions étudiantes')),
        ],
        options={
            'verbose_name': 'Paramètres de la plateforme',
            'default_permissions': (),
            'permissions': (
                ('access_dashboard', 'Dashboard'),
                ('access_visualizations', 'Visualisation des données'),
                ('access_central', 'Tendances centrales'),
                ('access_variability', 'Variabilité'),
                ('access_combinatorics', 'Analyse combinatoire'),
                ('access_discrete', 'Probabilité discrète'),
                ('access_conditional', 'Probabilité conditionnelle'),
                ('access_distributions', 'Lois de probabilité'),
                ('import_data', 'Importation Excel / CSV'),
                ('export_data', 'Exportation Excel'),
                ('download_charts', 'Téléchargement des graphiques'),
                ('view_admin_dashboard', 'Consulter le tableau de bord administrateur'),
                ('manage_students', 'Gérer les comptes étudiants'),
                ('manage_permissions', 'Modifier les permissions étudiantes'),
                ('manage_platform', 'Gérer les inscriptions et les paramètres'),
            ),
        },
    )]
