from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.translation import gettext_lazy as _
from django.contrib import messages
from .models import Subject, Course, CourseMaterial
from accounts.middleware import log_action


@login_required
def subject_list(request):
    subjects = Subject.objects.select_related('faculty').filter(is_active=True)
    return render(request, 'courses/subject_list.html', {'subjects': subjects})


@login_required
def course_list(request):
    user = request.user
    if user.is_student:
        if hasattr(user, 'student_profile') and user.student_profile.group:
            courses = Course.objects.filter(
                group=user.student_profile.group, is_active=True
            ).select_related('subject', 'teacher', 'group')
        else:
            courses = Course.objects.none()
    elif user.is_teacher:
        courses = Course.objects.filter(teacher=user, is_active=True).select_related('subject', 'group')
    else:
        courses = Course.objects.filter(is_active=True).select_related('subject', 'teacher', 'group')
    return render(request, 'courses/list.html', {'courses': courses})


@login_required
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    materials = course.materials.filter(is_published=True).order_by('order')
    return render(request, 'courses/detail.html', {'course': course, 'materials': materials})


@login_required
def material_create(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk)
    if request.user.role not in ['teacher', 'super_admin', 'main_admin']:
        return redirect('courses:detail', pk=course_pk)
    if request.method == 'POST':
        from .forms import MaterialForm
        form = MaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.course = course
            material.created_by = request.user
            material.save()
            messages.success(request, _('Material added'))
            log_action(request.user, 'ADD_MATERIAL', 'CourseMaterial', str(material.pk), str(material), request=request)
            return redirect('courses:detail', pk=course_pk)
    else:
        from .forms import MaterialForm
        form = MaterialForm()
    return render(request, 'courses/material_form.html', {'form': form, 'course': course})


@login_required
def subject_create(request):
    if request.user.role not in ['super_admin', 'main_admin']:
        return redirect('dashboard:index')
    if request.method == 'POST':
        from .forms import SubjectForm
        form = SubjectForm(request.POST)
        if form.is_valid():
            subject = form.save()
            messages.success(request, _('Subject created'))
            return redirect('courses:subject_list')
    else:
        from .forms import SubjectForm
        form = SubjectForm()
    return render(request, 'courses/subject_form.html', {'form': form})


@login_required
def course_create(request):
    if request.user.role not in ['super_admin', 'main_admin']:
        return redirect('dashboard:index')
    if request.method == 'POST':
        from .forms import CourseForm
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save()
            messages.success(request, _('Course created'))
            return redirect('courses:list')
    else:
        from .forms import CourseForm
        form = CourseForm()
    return render(request, 'courses/course_form.html', {'form': form})
