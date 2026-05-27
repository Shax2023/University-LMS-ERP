from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.index, name='index'),
    path('audit-log/', views.audit_log_view, name='audit_log'),
    path('users/', views.admin_users, name='users'),
    path('faculties/', views.admin_faculties, name='faculties'),
    path('groups/', views.admin_groups, name='groups'),
    path('password-resets/', views.password_reset_list, name='password_resets'),
]
