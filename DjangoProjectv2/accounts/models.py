from django.db import models

from .access import STUDENT_PERMISSIONS


class PlatformSettings(models.Model):
    registration_enabled = models.BooleanField('Autoriser les inscriptions étudiantes', default=False)

    class Meta:
        verbose_name = 'Paramètres de la plateforme'
        default_permissions = ()
        permissions = STUDENT_PERMISSIONS + (
            ('view_admin_dashboard', 'Consulter le tableau de bord administrateur'),
            ('manage_students', 'Gérer les comptes étudiants'),
            ('manage_permissions', 'Modifier les permissions étudiantes'),
            ('manage_platform', 'Gérer les inscriptions et les paramètres'),
        )

    @classmethod
    def load(cls):
        return cls.objects.get_or_create(pk=1)[0]
