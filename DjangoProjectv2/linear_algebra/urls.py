from django.urls import path

from . import views

app_name = 'linear_algebra'
urlpatterns = [
    path('', views.index, name='index'),
    path('api/<slug:topic>/calculer/', views.calculate_api, name='calculate'),
    path('api/<slug:topic>/exercices/', views.exercise_api, name='exercise'),
    path('<slug:topic>/', views.lesson, name='lesson'),
]
