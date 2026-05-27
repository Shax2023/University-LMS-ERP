from django.urls import path
from . import views

app_name = 'livestream'

urlpatterns = [
    path('', views.class_list, name='list'),
    path('create/', views.class_create, name='create'),
    path('<int:pk>/join/', views.class_join, name='join'),
    path('<int:pk>/end/', views.class_end, name='end'),
]
