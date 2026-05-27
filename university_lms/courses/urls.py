from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('subjects/', views.subject_list, name='subject_list'),
    path('subjects/create/', views.subject_create, name='subject_create'),
    path('', views.course_list, name='list'),
    path('create/', views.course_create, name='create'),
    path('<int:pk>/', views.course_detail, name='detail'),
    path('<int:course_pk>/materials/add/', views.material_create, name='material_create'),
]
