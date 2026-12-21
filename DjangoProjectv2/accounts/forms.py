from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Permission

from .access import STUDENT_PERMISSIONS
from .models import PlatformSettings

User = get_user_model()


class UniqueEmailMixin:
    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        users = User.objects.filter(email__iexact=email)
        if self.instance.pk:
            users = users.exclude(pk=self.instance.pk)
        if users.exists():
            raise forms.ValidationError('Cette adresse email est déjà utilisée.')
        return email


class StudentCreateForm(UniqueEmailMixin, UserCreationForm):
    email = forms.EmailField(label='Adresse email', required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')
        labels = {'first_name': 'Prénom', 'last_name': 'Nom'}


class ProfileForm(UniqueEmailMixin, forms.ModelForm):
    email = forms.EmailField(label='Adresse email', required=True)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        labels = {'first_name': 'Prénom', 'last_name': 'Nom'}


class StudentEditForm(ProfileForm):
    class Meta(ProfileForm.Meta):
        fields = ('first_name', 'last_name', 'email', 'is_active')
        labels = {**ProfileForm.Meta.labels, 'is_active': 'Compte actif'}


class StudentPermissionsForm(forms.Form):
    permissions = forms.MultipleChoiceField(
        label='Modules et actions autorisés', choices=STUDENT_PERMISSIONS,
        widget=forms.CheckboxSelectMultiple, required=False,
    )

    def __init__(self, *args, student, **kwargs):
        self.student = student
        self.inherited = set(student.groups.values_list(
            'permissions__codename', flat=True
        ).filter(permissions__content_type__app_label='accounts'))
        super().__init__(*args, **kwargs)
        self.fields['permissions'].initial = [
            code for code, _ in STUDENT_PERMISSIONS
            if student.has_perm('accounts.' + code)
        ]

    def clean_permissions(self):
        chosen = set(self.cleaned_data['permissions'])
        inherited_modules = self.inherited & {code for code, _ in STUDENT_PERMISSIONS}
        if inherited_modules - chosen:
            raise forms.ValidationError(
                'Un accès hérité d’un groupe ne peut pas être retiré individuellement. '
                'Un superutilisateur doit d’abord corriger les permissions de ce groupe dans /admin/.'
            )
        return chosen

    def save(self):
        # Never edit auth permissions or shared groups through this form.
        allowed = Permission.objects.filter(
            content_type__app_label='accounts', content_type__model='platformsettings',
            codename__in=[code for code, _ in STUDENT_PERMISSIONS],
        )
        self.student.user_permissions.remove(*allowed)
        self.student.user_permissions.add(*allowed.filter(codename__in=self.cleaned_data['permissions']))


class PlatformSettingsForm(forms.ModelForm):
    class Meta:
        model = PlatformSettings
        fields = ('registration_enabled',)
