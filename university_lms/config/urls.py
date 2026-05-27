from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns
from django.urls import path, include

urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')),
]

urlpatterns += i18n_patterns(
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
    path('students/', include('students.urls', namespace='students')),
    path('teachers/', include('teachers.urls', namespace='teachers')),
    path('tutors/', include('tutors.urls', namespace='tutors')),
    path('courses/', include('courses.urls', namespace='courses')),
    path('exams/', include('exams.urls', namespace='exams')),
    path('schedules/', include('schedules.urls', namespace='schedules')),
    path('livestream/', include('livestream.urls', namespace='livestream')),
    path('notifications/', include('notifications.urls', namespace='notifications')),
    path('', include('dashboard.urls_root')),
    prefix_default_language=False,
)

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
