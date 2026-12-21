from django.urls import path, include
from django.contrib import admin

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('algebre-lineaire/', include('linear_algebra.urls')),
    path('', include('stat_app.urls')),
]

handler403 = 'accounts.views.permission_denied_view'
