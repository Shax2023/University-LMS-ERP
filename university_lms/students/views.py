from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.translation import gettext_lazy as _
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.db.models import Q
from accounts.models import User, Group, Faculty
from .models import Student, Attendance
from accounts.middleware import log_action
import json


def require_role(*roles):
    from functools import wraps
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped(request, *args, **kwargs):
            if request.user.role not in roles:
                from django.http import HttpResponseForbidden
                return HttpResponseForbidden(_('Access denied'))
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


@login_required
def student_list(request):
    if not request.user.role in ['super_admin', 'main_admin', 'tutor', 'teacher']:
        return redirect('dashboard:index')

    students = Student.objects.select_related('user', 'group', 'faculty').filter(is_active=True)

    q = request.GET.get('q', '')
    faculty_id = request.GET.get('faculty', '')
    group_id = request.GET.get('group', '')

    if q:
        students = students.filter(
            Q(user__first_name__icontains=q) |
            Q(user__last_name__icontains=q) |
            Q(user__student_id__icontains=q)
        )
    if faculty_id:
        students = students.filter(faculty_id=faculty_id)
    if group_id:
        students = students.filter(group_id=group_id)

    paginator = Paginator(students, 25)
    page = paginator.get_page(request.GET.get('page'))
    faculties = Faculty.objects.filter(is_active=True)
    groups = Group.objects.filter(is_active=True)

    return render(request, 'students/list.html', {
        'page_obj': page,
        'faculties': faculties,
        'groups': groups,
        'q': q,
    })


@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.user.role == 'student':
        if not hasattr(request.user, 'student_profile') or request.user.student_profile.pk != pk:
            return redirect('dashboard:index')

    attendances = Attendance.objects.filter(student=student).order_by('-date')[:30]
    return render(request, 'students/detail.html', {
        'student': student,
        'attendances': attendances,
    })


@login_required
def student_create(request):
    if request.user.role not in ['super_admin', 'main_admin', 'tutor']:
        return redirect('dashboard:index')
    if request.method == 'POST':
        from .forms import StudentCreateForm
        form = StudentCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, _('Student created successfully'))
            log_action(request.user, 'CREATE_STUDENT', 'Student', str(user.pk), str(user), request=request)
            return redirect('students:list')
    else:
        from .forms import StudentCreateForm
        form = StudentCreateForm()
    return render(request, 'students/create.html', {'form': form})


@login_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.user.role not in ['super_admin', 'main_admin', 'tutor']:
        return redirect('dashboard:index')
    if request.method == 'POST':
        from .forms import StudentEditForm
        form = StudentEditForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, _('Student updated'))
            log_action(request.user, 'EDIT_STUDENT', 'Student', str(student.pk), str(student), request=request)
            return redirect('students:detail', pk=student.pk)
    else:
        from .forms import StudentEditForm
        form = StudentEditForm(instance=student)
    return render(request, 'students/edit.html', {'form': form, 'student': student})


@login_required
def attendance_mark(request):
    if request.user.role not in ['teacher', 'tutor', 'main_admin', 'super_admin']:
        return redirect('dashboard:index')
    if request.method == 'POST':
        data = json.loads(request.body)
        for item in data.get('records', []):
            Attendance.objects.update_or_create(
                student_id=item['student_id'],
                subject_id=item['subject_id'],
                date=item['date'],
                defaults={
                    'status': item['status'],
                    'marked_by': request.user,
                }
            )
        return JsonResponse({'success': True})
    return render(request, 'students/attendance.html')
