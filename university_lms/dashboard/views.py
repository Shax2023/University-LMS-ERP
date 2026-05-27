from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg, Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from accounts.models import User, Faculty, Group, AuditLog
from students.models import Student, Attendance
from exams.models import ExamAttempt, Test
from courses.models import Course
from livestream.models import LiveClass
from notifications.models import Notification
import json
from datetime import timedelta


@login_required
def index(request):
    user = request.user
    role = user.role

    if role == User.SUPER_ADMIN:
        return super_admin_dashboard(request)
    elif role == User.MAIN_ADMIN:
        return main_admin_dashboard(request)
    elif role == User.TUTOR:
        return tutor_dashboard(request)
    elif role == User.TEACHER:
        return teacher_dashboard(request)
    elif role == User.STUDENT:
        return student_dashboard(request)
    else:
        return render(request, 'dashboard/index.html', {})


def super_admin_dashboard(request):
    now = timezone.now()
    last_week = now - timedelta(days=7)
    last_month = now - timedelta(days=30)

    total_students = Student.objects.filter(is_active=True).count()
    total_teachers = User.objects.filter(role=User.TEACHER, is_active=True).count()
    total_groups = Group.objects.filter(is_active=True).count()
    total_faculties = Faculty.objects.filter(is_active=True).count()
    total_courses = Course.objects.filter(is_active=True).count()
    total_tests = Test.objects.filter(is_published=True).count()
    total_attempts = ExamAttempt.objects.filter(started_at__gte=last_month).count()
    avg_score = ExamAttempt.objects.filter(status='graded').aggregate(avg=Avg('percentage'))['avg'] or 0

    live_classes = LiveClass.objects.filter(status=LiveClass.LIVE).count()
    recent_logins = User.objects.filter(last_login__gte=last_week).count()

    students_by_faculty = list(
        Faculty.objects.annotate(count=Count('students')).values('name_uz', 'count')
    )

    daily_attempts = []
    for i in range(7):
        day = now - timedelta(days=i)
        count = ExamAttempt.objects.filter(
            started_at__date=day.date()
        ).count()
        daily_attempts.append({'date': day.strftime('%d/%m'), 'count': count})
    daily_attempts.reverse()

    audit_logs = AuditLog.objects.select_related('user').order_by('-timestamp')[:20]

    return render(request, 'dashboard/super_admin.html', {
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_groups': total_groups,
        'total_faculties': total_faculties,
        'total_courses': total_courses,
        'total_tests': total_tests,
        'total_attempts': total_attempts,
        'avg_score': round(avg_score, 1),
        'live_classes': live_classes,
        'recent_logins': recent_logins,
        'students_by_faculty': json.dumps(students_by_faculty),
        'daily_attempts': json.dumps(daily_attempts),
        'audit_logs': audit_logs,
    })


def main_admin_dashboard(request):
    user = request.user
    try:
        perm = user.admin_permissions
        groups = perm.groups.all()
        faculties = perm.faculties.all()
    except Exception:
        groups = Group.objects.none()
        faculties = Faculty.objects.none()

    students = Student.objects.filter(group__in=groups, is_active=True) if groups.exists() else Student.objects.filter(is_active=True)
    total_students = students.count()
    total_groups = groups.count() if groups.exists() else Group.objects.filter(is_active=True).count()

    password_resets = 0
    try:
        from accounts.models import PasswordResetRequest
        password_resets = PasswordResetRequest.objects.filter(status='pending').count()
    except Exception:
        pass

    recent_tests = Test.objects.filter(is_published=True).order_by('-created_at')[:5]

    return render(request, 'dashboard/main_admin.html', {
        'total_students': total_students,
        'total_groups': total_groups,
        'password_resets': password_resets,
        'recent_tests': recent_tests,
        'faculties': faculties,
        'groups': groups,
    })


def tutor_dashboard(request):
    user = request.user
    tutor = getattr(user, 'tutor_profile', None)
    groups = tutor.groups.all() if tutor else Group.objects.none()

    students = Student.objects.filter(group__in=groups, is_active=True)
    total_students = students.count()

    today = timezone.now().date()
    schedules = []
    try:
        from schedules.models import Schedule
        schedules = Schedule.objects.filter(
            group__in=groups, day_of_week=today.weekday() + 1, is_active=True
        ).select_related('subject', 'teacher')
    except Exception:
        pass

    notifications = Notification.objects.filter(recipient=user, is_read=False)[:5]

    return render(request, 'dashboard/tutor.html', {
        'groups': groups,
        'total_students': total_students,
        'schedules': schedules,
        'notifications': notifications,
    })


def teacher_dashboard(request):
    user = request.user
    courses = Course.objects.filter(teacher=user, is_active=True).select_related('subject', 'group')
    tests = Test.objects.filter(created_by=user).order_by('-created_at')[:5]

    live_classes = LiveClass.objects.filter(teacher=user, status__in=[LiveClass.SCHEDULED, LiveClass.LIVE])[:3]

    recent_attempts = ExamAttempt.objects.filter(
        test__created_by=user, status='graded'
    ).select_related('student__user', 'test').order_by('-started_at')[:10]

    total_students = Student.objects.filter(group__in=[c.group for c in courses], is_active=True).count()

    return render(request, 'dashboard/teacher.html', {
        'courses': courses,
        'tests': tests,
        'live_classes': live_classes,
        'recent_attempts': recent_attempts,
        'total_students': total_students,
    })


def student_dashboard(request):
    user = request.user
    student = getattr(user, 'student_profile', None)

    if not student:
        return render(request, 'dashboard/student.html', {'no_profile': True})

    courses = Course.objects.filter(group=student.group, is_active=True).select_related('subject', 'teacher') if student.group else []

    available_tests = []
    if student.group:
        available_tests = Test.objects.filter(
            group=student.group, is_published=True
        ).select_related('subject')

    recent_attempts = ExamAttempt.objects.filter(
        student=student, status='graded'
    ).select_related('test').order_by('-started_at')[:5]

    today = timezone.now().date()
    today_schedule = []
    if student.group:
        try:
            from schedules.models import Schedule
            today_schedule = Schedule.objects.filter(
                group=student.group, day_of_week=today.weekday() + 1, is_active=True
            ).select_related('subject', 'teacher')
        except Exception:
            pass

    live_classes = []
    if student.group:
        live_classes = LiveClass.objects.filter(
            groups=student.group, status__in=[LiveClass.LIVE, LiveClass.SCHEDULED]
        ).select_related('teacher', 'subject')

    notifications = Notification.objects.filter(recipient=user, is_read=False)[:5]

    attendance_rate = 0
    attendances = Attendance.objects.filter(student=student)
    if attendances.exists():
        present = attendances.filter(status='present').count()
        attendance_rate = round(present / attendances.count() * 100, 1)

    gpa = student.get_gpa()

    return render(request, 'dashboard/student.html', {
        'student': student,
        'courses': courses,
        'available_tests': available_tests,
        'recent_attempts': recent_attempts,
        'today_schedule': today_schedule,
        'live_classes': live_classes,
        'notifications': notifications,
        'attendance_rate': attendance_rate,
        'gpa': gpa,
    })


@login_required
def audit_log_view(request):
    if request.user.role not in ['super_admin', 'main_admin']:
        return redirect('dashboard:index')
    logs = AuditLog.objects.select_related('user').order_by('-timestamp')
    from django.core.paginator import Paginator
    paginator = Paginator(logs, 50)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'dashboard/audit_log.html', {'page_obj': page})


@login_required
def admin_users(request):
    if request.user.role not in ['super_admin', 'main_admin']:
        return redirect('dashboard:index')
    role_filter = request.GET.get('role', '')
    users = User.objects.filter(is_active=True)
    if role_filter:
        users = users.filter(role=role_filter)
    from django.core.paginator import Paginator
    paginator = Paginator(users, 25)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'dashboard/users.html', {
        'page_obj': page,
        'roles': User.ROLE_CHOICES,
        'role_filter': role_filter,
    })


@login_required
def admin_faculties(request):
    if request.user.role not in ['super_admin', 'main_admin']:
        return redirect('dashboard:index')
    faculties = Faculty.objects.annotate(
        student_count=Count('students'),
        teacher_count=Count('teachers'),
        group_count=Count('groups')
    ).filter(is_active=True)
    return render(request, 'dashboard/faculties.html', {'faculties': faculties})


@login_required
def admin_groups(request):
    if request.user.role not in ['super_admin', 'main_admin', 'tutor']:
        return redirect('dashboard:index')
    groups = Group.objects.select_related('faculty', 'direction', 'tutor').annotate(
        student_count=Count('students')
    ).filter(is_active=True)
    return render(request, 'dashboard/groups.html', {'groups': groups})


@login_required
def password_reset_list(request):
    if request.user.role not in ['super_admin', 'main_admin', 'tutor']:
        return redirect('dashboard:index')
    from accounts.models import PasswordResetRequest
    from django.utils import timezone
    reqs = PasswordResetRequest.objects.select_related('user').filter(status='pending').order_by('-created_at')
    if request.method == 'POST':
        req_id = request.POST.get('req_id')
        action = request.POST.get('action')
        req = PasswordResetRequest.objects.get(pk=req_id)
        if action == 'approve':
            req.status = 'approved'
            req.resolved_by = request.user
            req.resolved_at = timezone.now()
            req.save()
            if req.user:
                new_pass = req.user.student_profile.passport_series if hasattr(req.user, 'student_profile') else 'password123'
                req.user.set_password(new_pass)
                req.user.save()
            from notifications.models import create_notification
            if req.user:
                create_notification(req.user, _('Password Reset'), _('Your password has been reset to your passport series.'), 'success')
        elif action == 'reject':
            req.status = 'rejected'
            req.resolved_by = request.user
            req.resolved_at = timezone.now()
            req.save()
        return redirect('dashboard:password_resets')
    return render(request, 'dashboard/password_resets.html', {'reqs': reqs})
