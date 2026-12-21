from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import views

app_name = 'accounts'
urlpatterns = [
    path('home/', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('password/change/', auth_views.PasswordChangeView.as_view(
        template_name='accounts/password_change.html', success_url=reverse_lazy('accounts:password_change_done')
    ), name='password_change'),
    path('password/change/done/', auth_views.PasswordChangeDoneView.as_view(
        template_name='accounts/password_change_done.html'
    ), name='password_change_done'),
    path('password/reset/', views.PasswordResetView.as_view(), name='password_reset'),
    path('password/reset/sent/', auth_views.PasswordResetDoneView.as_view(
        template_name='accounts/auth_notice.html', extra_context={
            'heading': 'Consultez votre boîte email',
            'notice': 'Si un compte actif correspond à cette adresse, un lien sécurisé vous sera envoyé. Le lien expire après une heure.',
        }
    ), name='password_reset_done'),
    path('password/reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='accounts/password_reset_confirm.html',
        success_url=reverse_lazy('accounts:password_reset_complete')
    ), name='password_reset_confirm'),
    path('password/reset/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='accounts/auth_notice.html', extra_context={
            'heading': 'Mot de passe réinitialisé', 'notice': 'Vous pouvez maintenant vous connecter avec votre nouveau mot de passe.',
        }
    ), name='password_reset_complete'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/students/', views.students, name='students'),
    path('admin-dashboard/students/create/', views.student_create, name='student_create'),
    path('admin-dashboard/students/<int:pk>/edit/', views.student_edit, name='student_edit'),
    path('admin-dashboard/students/<int:pk>/toggle/', views.student_toggle, name='student_toggle'),
    path('admin-dashboard/students/<int:pk>/permissions/', views.student_permissions, name='student_permissions'),
    path('admin-dashboard/students/<int:pk>/reset-password/', views.student_reset_password, name='student_reset_password'),
    path('admin-dashboard/settings/', views.platform_settings, name='settings'),
    path('admin-dashboard/roles/', views.roles, name='roles'),
]
