from django.urls import path
from . import views

app_name = 'exams'

urlpatterns = [
    path('', views.test_list, name='list'),
    path('create/', views.test_create, name='create'),
    path('<int:pk>/', views.test_detail, name='detail'),
    path('<int:pk>/questions/', views.question_list, name='question_list'),
    path('<int:test_pk>/questions/add/', views.question_create, name='question_create'),
    path('<int:test_pk>/start/', views.start_attempt, name='start'),
    path('attempt/<int:pk>/', views.take_exam, name='take'),
    path('attempt/<int:attempt_pk>/save/', views.save_answer, name='save_answer'),
    path('attempt/<int:pk>/submit/', views.submit_exam, name='submit'),
    path('attempt/<int:pk>/result/', views.exam_result, name='result'),
    path('import/', views.test_import, name='import'),
]
